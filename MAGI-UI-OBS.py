import datetime
import hashlib
import html
import json
from enum import Enum
from typing import Dict, Tuple

import streamlit as st
from fpdf import FPDF
from groq import Groq

st.set_page_config(page_title="MAGI SYSTEM", page_icon="⬢", layout="centered")


# ============================================
# LÓGICA DE DELIBERACIÓN
# ============================================
MODELO = "openai/gpt-oss-120b"
MODELO_VOZ = "whisper-large-v3-turbo"


NODOS = {
    "MELCHIOR": {"temp": 0.3,
                 "rol": "la científica: lógica, evidencia, riesgos medibles"},
    "BALTHASAR": {"temp": 0.5,
                  "rol": "la madre: ética, protección de las personas, a quién se daña"},
    "CASPER": {"temp": 0.7,
               "rol": "la mujer: intuición, deseo, interés propio y viabilidad práctica"},
}


KANJI = {"APROBADO": "承 認", "RECHAZADO": "否 定", "ABSTENCION": "保 留"}


class DecisionType(Enum):
    APPROVED = "APPROVED"
    DENIED = "DENIED"
    UNCERTAIN = "UNCERTAIN"
    NEEDS_MORE_DATA = "NEEDS_MORE_DATA"


def color_voto(estado: str) -> str:
    return {"承 認": "#00FFC8", "否 定": "#FF0000", "保 留": "#FFCC00"}.get(estado, "#888888")


def escribir(texto: str, inicio: float = 0.0) -> Tuple[str, float]:
    """Hace aparecer el texto palabra por palabra (solo CSS, no bloquea la app)"""
    paso = min(0.06, 10 / max(len(texto.split()), 1))  # ningún texto tarda más de 10 s
    t, lineas = inicio, []
    for linea in texto.split("\n"):
        palabras = []
        for palabra in linea.split():
            palabras.append(f'<span class="w" style="animation-delay:{t:.2f}s">{html.escape(palabra)}</span>')
            t += paso
        lineas.append(" ".join(palabras))
    return "<br>".join(lineas), t


def leer_voto(texto: str) -> Dict:
    """Valida el JSON del nodo. Ante cualquier duda, abstención."""
    try:
        datos = json.loads(texto)
        voto = str(datos["voto"]).strip().upper().replace("Ó", "O")
        if voto not in KANJI:
            raise ValueError("voto no reconocido")
        confianza = min(max(float(datos.get("confianza", 0)), 0.0), 1.0)
        return {"voto": voto, "confianza": confianza, "razon": str(datos.get("razon", ""))}
    except (ValueError, KeyError, TypeError, AttributeError):
        return {"voto": "ABSTENCION", "confianza": 0.0,
                "razon": "El nodo no devolvió un voto válido."}


def decidir(votos: Dict) -> Tuple[DecisionType, float]:
    """Mayoría de 2 de 3. La confianza es el promedio de la mayoría."""
    for voto, decision in (("APROBADO", DecisionType.APPROVED),
                           ("RECHAZADO", DecisionType.DENIED)):
        mayoria = [v["confianza"] for v in votos.values() if v["voto"] == voto]
        if len(mayoria) >= 2:
            return decision, sum(mayoria) / len(mayoria)
    return DecisionType.UNCERTAIN, 0.0


class MAGIDebateSystem:
    def __init__(self, client: Groq):
        self.client = client

    def _preguntar(self, sistema: str, usuario: str, temp: float, **extra) -> str:
        respuesta = self.client.chat.completions.create(
            messages=[{"role": "system", "content": sistema},
                      {"role": "user", "content": usuario}],
            model=MODELO, temperature=temp, max_tokens=3000, **extra)
        return respuesta.choices[0].message.content or ""

    def consultar_nodo(self, nombre: str, dilema: str) -> Dict:
        sistema = (
            f"Eres {nombre}, del sistema MAGI. Representas {NODOS[nombre]['rol']}. "
            "Responde en español y SOLO con un objeto JSON con estas claves: "
            '"voto" ("APROBADO", "RECHAZADO" o "ABSTENCION"), '
            '"confianza" (número de 0 a 1) y "razon" (texto de máximo 150 palabras). '
            "Usa ABSTENCION si faltan datos o la consulta no se puede aprobar ni rechazar.")
        return leer_voto(self._preguntar(sistema, dilema, NODOS[nombre]["temp"],
                                         response_format={"type": "json_object"}))

    def debatir(self, votos: Dict, dilema: str) -> Dict[str, str]:
        criticas = {}
        for nombre in NODOS:
            otros = "\n\n".join(f"{n} votó {v['voto']}: {v['razon']}"
                                 for n, v in votos.items() if n != nombre)
            criticas[nombre] = self._preguntar(
                f"Eres {nombre}, del sistema MAGI. Representas {NODOS[nombre]['rol']}.",
                f"Dilema: {dilema}\n\n{otros}\n\n"
                "En máximo 100 palabras, señala los puntos ciegos de estos análisis.",
                NODOS[nombre]["temp"])
        return criticas

    def sintetizar(self, dilema: str, votos: Dict, criticas: Dict, veredicto: DecisionType) -> str:
        datos = json.dumps({"votos": votos, "criticas": criticas}, ensure_ascii=False)
        return self._preguntar(
            "Eres el sistema MAGI integrado. El veredicto ya está decidido y no puedes cambiarlo. "
            "Explica en español, en texto plano sin Markdown, el razonamiento, los desacuerdos y las acciones recomendadas. "
            "Si es UNCERTAIN, di que no hubo consenso y qué información falta.",
            f"Dilema: {dilema}\nVeredicto: {veredicto.value}\nDeliberación: {datos}", 0.4)


def reiniciar_deliberacion():
    st.session_state.magi_states = {n: "待 機" for n in NODOS}
    st.session_state.magi_responses = {k: "" for k in [*NODOS, "FINAL", "DILEMA"]}
    st.session_state.real_decisions = {}
    st.session_state.final_decision = None

def transcribir(client: Groq, audio) -> str:
    """Convierte la grabación del micrófono en texto"""
    respuesta = client.audio.transcriptions.create(
        file=("voz.wav", audio.getvalue()), model=MODELO_VOZ, language="es", temperature=0.0)
    return respuesta.text.strip()


# ============================================
# REPORTE PDF
# ============================================
def texto_pdf(texto: str) -> str:
    """Conserva tildes, ñ y ¿; sustituye los signos que la fuente no tiene"""
    for raro, simple in {"\u2014": "-", "\u2013": "-", "\u2011": "-", "\u201c": '"', "\u201d": '"',
                         "\u2018": "'", "\u2019": "'", "\u2026": "...", "\u2022": "-",
                         "\u202f": " "}.items():
        texto = texto.replace(raro, simple)
    return texto.encode("latin-1", "replace").decode("latin-1")


def crear_pdf(respuestas: Dict, votos: Dict, veredicto: str) -> bytes:
    pdf = FPDF()
    pdf.add_page()

    def bloque(texto, tamano=10, color=(30, 30, 30), estilo=""):
        pdf.set_font("Helvetica", estilo, tamano)
        pdf.set_text_color(*color)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(0, tamano * 0.55, texto_pdf(texto))

    codigo = hashlib.md5(respuestas["DILEMA"].encode()).hexdigest()[:8].upper()
    bloque("MAGI SYSTEM - REPORTE DE DELIBERACIÓN", 16, (200, 80, 0), "B")
    bloque(f"MAGI-{codigo}  |  {datetime.datetime.now():%Y-%m-%d %H:%M}", 9, (90, 90, 90))
    pdf.ln(6)
    bloque("Consulta", 12, (200, 80, 0), "B")
    bloque(respuestas["DILEMA"])
    for nombre in NODOS:
        pdf.ln(5)
        bloque(f"{nombre} - {votos[nombre]['voto']}", 12, (200, 80, 0), "B")
        bloque(respuestas[nombre])
    pdf.ln(5)
    bloque(f"Resolución final: {veredicto}", 13, (180, 0, 0), "B")
    bloque(respuestas["FINAL"])
    salida = pdf.output(dest="S")  # str en fpdf antiguo, bytes en fpdf2
    return salida.encode("latin-1") if isinstance(salida, str) else bytes(salida)


# ============================================
# ESTADO
# ============================================
if "magi_states" not in st.session_state:
    reiniciar_deliberacion()
    st.session_state.history = []


# ============================================
# ESTILOS
# ============================================
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@500;700;900&display=swap');
.stApp{background:#000;color:#FF8800;font-family:'Share Tech Mono',monospace}
header[data-testid="stHeader"]{background:transparent}
.block-container{max-width:980px;padding-top:2.5rem;padding-bottom:2rem}
.cabecera{text-align:center;margin-bottom:6px}
.cabecera .t{font:900 clamp(1.7rem,5vw,2.8rem) 'Orbitron',sans-serif;color:#FF7A00;letter-spacing:6px}
.cabecera .s{color:#B87020;letter-spacing:4px;font-size:.85rem;margin-top:4px}
.consola,.tarjeta,.st-key-consulta{border:1.5px solid rgba(255,136,0,.55);border-radius:24px;background:#080400;
 animation:respirar 3.5s ease-in-out infinite}
.consola{padding:20px;margin-bottom:16px}
.rejilla+.tarjeta{margin-bottom:16px}
[data-testid="stToolbar"],[data-testid="stDecoration"]{display:none}
.cinta{height:4px;border-radius:4px;background:linear-gradient(90deg,transparent,#FF8800,#FFD080,#FF8800,transparent);
 background-size:200% 100%;animation:fluir 4s linear infinite}
.titulo{display:flex;justify-content:space-between;gap:10px;letter-spacing:3px;margin:12px 4px}
.canal{display:grid;grid-template-columns:52px 1.2fr 2fr 112px;gap:14px;align-items:center;margin-top:10px;
 padding:12px 14px;border:1.5px solid var(--c);border-radius:18px;
 box-shadow:inset 0 0 22px color-mix(in srgb,var(--c) 14%,transparent)}
.num{font:900 1.6rem 'Orbitron',sans-serif;color:var(--c)}
.nom{font:700 1.05rem 'Orbitron',sans-serif;color:#FFB000;letter-spacing:2px}
.rol,.pct{color:#B87020;font-size:.75rem;letter-spacing:1px}
.barras{display:flex;gap:3px;height:20px}
.barras i{flex:1;border-radius:5px;background:#2a1600}
.barras i.on{background:var(--c);animation:latido 2.4s ease-in-out infinite}
.barras i.on:nth-child(3n){animation-delay:-.8s}.barras i.on:nth-child(3n+1){animation-delay:-1.6s}
.voto,.sello{border-radius:14px;text-align:center;white-space:nowrap;animation:sello 1.3s ease-in-out infinite}
.voto{font-size:1.7rem;line-height:1;color:#000;background:var(--c);padding:10px 0}
.resultado{display:flex;justify-content:space-between;align-items:center;margin-top:14px;padding:0 4px}
.lamparas b{display:inline-block;width:32px;height:12px;border-radius:8px;margin-right:6px;background:var(--c);
 box-shadow:0 0 10px var(--c);animation:latido 1.2s ease-in-out infinite}
.lamparas b:nth-child(2){animation-delay:-.4s}.lamparas b:nth-child(3){animation-delay:-.8s}
.fallo{font:900 clamp(1.3rem,4vw,2rem) 'Orbitron',sans-serif;letter-spacing:5px}
.rejilla{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-bottom:14px}
.tarjeta{padding:16px;overflow-wrap:anywhere}
.encabezado{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:12px;
 padding-bottom:10px;border-bottom:1px solid rgba(255,136,0,.35)}
.encabezado .nom{font-size:.9rem;letter-spacing:1px}
.sello{color:var(--c);border:1.5px solid var(--c);padding:3px 10px;font-size:1.05rem}
.texto{color:#FF9A2E;line-height:1.65;font-size:.92rem}
.st-key-descarga button{min-height:60px;border-radius:30px;border:1.5px solid #FF8800;background:#120900;
 color:#FFB000;letter-spacing:3px;animation:respirar 3s ease-in-out infinite}
.st-key-descarga button:hover{background:#FF8800;color:#000;border-color:#FF8800}
.st-key-consulta{padding:22px}
.consulta-titulo{display:flex;justify-content:center;align-items:center;gap:14px;color:#FFB000;text-align:center;
 font:700 1.3rem 'Orbitron',sans-serif;letter-spacing:4px}
.consulta-titulo i{width:10px;height:10px;flex:none;border-radius:50%;background:#00FFC8;box-shadow:0 0 10px #00FFC8;
 animation:latido 1.4s ease-in-out infinite}
.consulta-ayuda{text-align:center;color:#B87020;margin:6px 0 4px;font-size:.85rem}
.st-key-consulta [data-testid="stChatInput"]>div{background:#120900;border:1.5px solid #FF8800;border-radius:30px;
 min-height:60px;justify-content:center;padding-left:10px;padding-right:6px}
.st-key-consulta [data-testid="stChatInput"] div{background-color:transparent}
.st-key-consulta textarea{color:#FFB000!important;caret-color:#FFB000}
.st-key-consulta textarea::placeholder{color:#B87020!important}
.st-key-consulta [data-testid="stChatInput"] button{color:#FFB000;border-radius:50%}
.stTextInput input{background:#120900;color:#FFB000}
[data-testid="stExpander"] details{border:1.5px solid rgba(255,136,0,.4);border-radius:20px;background:#080400}
[data-testid="stExpander"] summary,[data-testid="stExpander"] summary:hover{color:#FF8800}
.pie{text-align:center;color:#6b4a22;font-size:.75rem;letter-spacing:3px;margin-top:10px}
.w{opacity:0;animation:aparecer .25s ease-out forwards}
/* refinamiento */
.stApp{background:radial-gradient(ellipse 80% 45% at 50% 0,#1a0c00 0,#000 70%) fixed #000}
.cabecera{margin-bottom:18px}
.cabecera .t{background:linear-gradient(180deg,#FFC266,#FF7A00 65%);-webkit-background-clip:text;background-clip:text;
 color:transparent;padding-left:6px}
.cabecera .s{display:flex;align-items:center;justify-content:center;gap:14px}
.cabecera .s::before,.cabecera .s::after{content:"";width:90px;height:1px;background:linear-gradient(90deg,transparent,#FF8800)}
.cabecera .s::after{transform:scaleX(-1)}
.consola,.tarjeta,.st-key-consulta{border-width:1px;background:linear-gradient(180deg,#120a02,#070300 60%)}
.titulo{font-size:.82rem;color:#FFA033}
.canal{border-width:1px;border-color:color-mix(in srgb,var(--c) 70%,transparent);
 background:linear-gradient(90deg,color-mix(in srgb,var(--c) 10%,transparent),transparent 45%);
 transition:transform .25s ease}
.canal:hover{transform:translateY(-2px)}
.barras{height:16px}.barras i{border-radius:8px}
.resultado{border-top:1px solid rgba(255,136,0,.25);padding-top:14px}
.tarjeta{border-top:3px solid var(--c,#FF8800)}
.texto{color:#FFC58A;font-size:.95rem;line-height:1.7}
.pie{display:flex;align-items:center;gap:14px}
.pie::before,.pie::after{content:"";flex:1;height:1px;background:rgba(255,136,0,.18)}
@media(max-width:700px){.cabecera .s::before,.cabecera .s::after{width:24px}}
@keyframes aparecer{to{opacity:1}}
@keyframes latido{0%,100%{opacity:1}50%{opacity:.4}}
@keyframes sello{0%,100%{filter:brightness(1.15) drop-shadow(0 0 8px rgba(255,200,120,.5))}50%{filter:brightness(.65)}}
@keyframes respirar{0%,100%{box-shadow:0 0 6px rgba(255,136,0,.12)}50%{box-shadow:0 0 20px rgba(255,136,0,.38)}}
@keyframes fluir{to{background-position:-200% 0}}
@media(max-width:700px){.rejilla{grid-template-columns:1fr}
 .canal{grid-template-columns:40px 1fr 88px}.medidor{grid-column:1/-1;order:5}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.w{opacity:1}}
</style>""", unsafe_allow_html=True)


# ============================================
# INTERFAZ
# ============================================
st.markdown('<div class="cabecera"><div class="t">MAGI SYSTEM</div>'
            '<div class="s">SISTEMA DE DELIBERACIÓN</div></div>', unsafe_allow_html=True)

api_key = st.secrets["GROQ_API_KEY"] if "GROQ_API_KEY" in st.secrets else ""
if not api_key:
    api_key = st.text_input("GROQ API KEY", type="password")

ROLES = {"MELCHIOR": "CIENCIA // DATOS", "BALTHASAR": "ÉTICA // PROTECCIÓN",
         "CASPER": "INTUICIÓN // PRÁCTICA"}
veredicto = st.session_state.final_decision
decision, color_decision = {
    "APPROVED": ("APPROVED", "#00FFC8"),
    "DENIED": ("DENIED", "#FF3030"),
    "UNCERTAIN": ("SIN CONSENSO", "#FFCC00"),
    None: ("EN ESPERA", "#FF8800"),
}[veredicto]


def color_de(nombre: str) -> str:
    estado = st.session_state.magi_states[nombre]
    return "#FF8800" if estado == "待 機" else color_voto(estado)


def canal(numero: int, nombre: str) -> str:
    confianza = st.session_state.real_decisions.get(nombre, {}).get("confianza", 0)
    barras = "".join(f'<i class="{"on" if i < round(confianza * 20) else ""}"></i>' for i in range(20))
    return (f'<div class="canal" style="--c:{color_de(nombre)}"><div class="num">0{numero}</div>'
            f'<div><div class="nom">{nombre}</div><div class="rol">{ROLES[nombre]}</div></div>'
            f'<div class="medidor"><div class="barras">{barras}</div>'
            f'<div class="pct">CONFIANZA {confianza:.0%}</div></div>'
            f'<div class="voto">{st.session_state.magi_states[nombre]}</div></div>')


lamparas = "".join(f'<b style="--c:{color_de(n)}"></b>' for n in NODOS)
st.markdown('<div class="consola"><div class="cinta"></div>'
            '<div class="titulo"><span>CONSEJO MAGI</span><span>MAYORÍA 2 DE 3</span></div>'
            + "".join(canal(i, n) for i, n in enumerate(NODOS, start=1))
            + f'<div class="resultado"><div class="lamparas">{lamparas}</div>'
            f'<div class="fallo" style="color:{color_decision}">{decision}</div></div></div>',
            unsafe_allow_html=True)

respuestas = st.session_state.magi_responses
if respuestas["FINAL"]:
    escritos = {n: escribir(respuestas[n]) for n in NODOS}
    resolucion, _ = escribir(respuestas["FINAL"], max(fin for _, fin in escritos.values()))

    tarjetas = "".join(
        f'<div class="tarjeta" style="--c:{color_de(n)}"><div class="encabezado"><span class="nom">{n}</span>'
        f'<span class="sello" style="--c:{color_de(n)}">{st.session_state.magi_states[n]}</span></div>'
        f'<div class="texto">{escritos[n][0]}</div></div>' for n in NODOS)
    st.markdown(f'<div class="rejilla">{tarjetas}</div>'
                f'<div class="tarjeta" style="--c:{color_decision}"><div class="encabezado"><span class="nom">RESOLUCIÓN FINAL</span>'
                f'<span class="sello" style="--c:{color_decision}">{decision}</span></div>'
                f'<div class="texto">{resolucion}</div></div>', unsafe_allow_html=True)

    st.download_button(
        "CLASSIFIED REPORT  ·  DOWNLOAD PDF",
        data=crear_pdf(respuestas, st.session_state.real_decisions, decision),
        file_name=f"MAGI_REPORT_{datetime.datetime.now():%Y%m%d_%H%M%S}.pdf",
        mime="application/pdf", key="descarga", use_container_width=True)

with st.container(key="consulta"):
    st.markdown('<div class="consulta-titulo"><i></i>ENTER CODE TO MAGI<i></i></div>'
                '<div class="consulta-ayuda">Escribe tu duda o usa el micrófono.</div>',
                unsafe_allow_html=True)
    entrada = st.chat_input("Enter code to MAGI...", accept_audio=True, disabled=not api_key)

if entrada and api_key:
    reiniciar_deliberacion()
    try:
        client = Groq(api_key=api_key)
        magi = MAGIDebateSystem(client)
        with st.status("MAGI DELIBERATION PROTOCOL", expanded=True) as status:
            dilema = entrada.text.strip()
            if entrada.audio:
                st.write("Transcribiendo la grabación...")
                dilema = f"{dilema} {transcribir(client, entrada.audio)}".strip()
            if not dilema:
                raise ValueError("No se entendió la grabación. Inténtalo otra vez.")
            st.text(f"> {dilema}")

            votos = {}
            for nombre in NODOS:
                st.write(f"{nombre}: analizando...")
                votos[nombre] = magi.consultar_nodo(nombre, dilema)
            st.write("Debate entre nodos...")
            criticas = magi.debatir(votos, dilema)
            resultado, confianza = decidir(votos)
            st.write("Redactando la resolución...")
            final = magi.sintetizar(dilema, votos, criticas, resultado)

        st.session_state.magi_responses = {
            **{n: v["razon"] for n, v in votos.items()}, "FINAL": final, "DILEMA": dilema}
        st.session_state.magi_states = {n: KANJI[v["voto"]] for n, v in votos.items()}
        st.session_state.real_decisions = votos
        st.session_state.final_decision = resultado.value
        st.session_state.history.append(
            (f"{datetime.datetime.now():%H:%M}", resultado.value, dilema))
        st.rerun()
    except Exception as e:
        st.error(f"CRITICAL SYSTEM ERROR: {str(e)[:300]}")

if st.session_state.history:
    with st.expander("HISTORIAL DE MISIONES"):
        for hora, resultado, consulta in reversed(st.session_state.history[-10:]):
            st.text(f"{hora}  {resultado:<10} {consulta[:70]}")

st.markdown('<div class="pie">MAGI PROJECT</div>', unsafe_allow_html=True)
