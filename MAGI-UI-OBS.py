import streamlit as st
from groq import Groq
from fpdf import FPDF
import datetime
import time
import unicodedata
import random
import re
import json
import os
import subprocess
import tempfile
import base64
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import requests
from collections import deque
import hashlib
import html

# ============================================
# CONFIGURACIÓN INICIAL MEJORADA
# ============================================
st.set_page_config(
    page_title="MAGI SYSTEM v4.0: AWAKENING",
    page_icon="⬢",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============================================
# SISTEMA DE TIPOS Y ENUMS
# ============================================
class NodeType(Enum):
    MELCHIOR = "MELCHIOR-1"
    BALTHASAR = "BALTHASAR-2"
    CASPER = "CASPER-3"
    INTEGRATED = "INTEGRATED"

class DecisionType(Enum):
    APPROVED = "APPROVED"
    DENIED = "DENIED"
    UNCERTAIN = "UNCERTAIN"
    NEEDS_MORE_DATA = "NEEDS_MORE_DATA"

class ActionType(Enum):
    SEARCH_WEB = "search_web"
    ANALYZE_DATA = "analyze_data"
    EXECUTE_CODE = "execute_code"
    GENERATE_REPORT = "generate_report"
    SOLVE_DILEMMA = "solve_dilemma"
    VOICE_COMMAND = "voice_command"
    SYSTEM_CONTROL = "system_control"
    COMPOSE_EMAIL = "compose_email"
    SCHEDULE_TASK = "schedule_task"

class VoiceProfile(Enum):
    MELCHIOR_VOICE = {"voice": "onyx", "speed": 0.9, "pitch": -8}
    BALTHASAR_VOICE = {"voice": "nova", "speed": 1.0, "pitch": 0}
    CASPER_VOICE = {"voice": "shimmer", "speed": 1.1, "pitch": +6}
    SYSTEM_VOICE = {"voice": "echo", "speed": 0.95, "pitch": -2}

# ============================================
# ESTRUCTURAS DE DATOS MEJORADAS
# ============================================
@dataclass
class NodeAnalysis:
    """Análisis completo de un nodo MAGI"""
    node: NodeType
    analysis: str
    confidence: float
    decision: DecisionType
    tools_used: List[str]
    references: List[str]
    emotional_state: str
    execution_time: float
    
@dataclass
class MAGIDecision:
    """Decisión final del sistema MAGI"""
    dilemma: str
    analyses: Dict[NodeType, NodeAnalysis]
    final_decision: DecisionType
    confidence_score: float
    reasoning_chain: List[str]
    minority_opinion: Optional[str]
    recommended_actions: List[str]
    timestamp: datetime.datetime

@dataclass
class MemoryEntry:
    """Entrada en la memoria del sistema"""
    content: Any
    importance: float
    timestamp: datetime.datetime
    access_count: int = 0
    tags: List[str] = field(default_factory=list)

# ============================================
# SISTEMA DE MEMORIA AVANZADO
# ============================================
class MAGIMemory:
    """Sistema de memoria jerárquica para MAGI"""
    
    def __init__(self, capacity: int = 100):
        self.short_term = deque(maxlen=10)
        self.long_term: Dict[str, MemoryEntry] = {}
        self.episodic: List[MemoryEntry] = []
        self.semantic: Dict[str, Any] = {}
        self.capacity = capacity
    
    def store(self, key: str, content: Any, importance: float = 0.5, tags: List[str] = None):
        """Almacena información con importancia ponderada"""
        entry = MemoryEntry(
            content=content,
            importance=importance,
            timestamp=datetime.datetime.now(),
            tags=tags or []
        )
        
        # Almacenamiento jerárquico
        if importance > 0.7:
            self.long_term[key] = entry
        elif importance > 0.3:
            self.episodic.append(entry)
        else:
            self.short_term.append(entry)
        
        # Limpieza de memoria si excede capacidad
        self._cleanup()
    
    def retrieve(self, query: str, k: int = 5) -> List[MemoryEntry]:
        """Recuperación semántica de memoria"""
        results = []
        
        # Búsqueda en todas las capas
        for memory_dict in [self.long_term, self.episodic, list(self.short_term)]:
            if isinstance(memory_dict, dict):
                for key, entry in memory_dict.items():
                    if query.lower() in key.lower() or any(query.lower() in tag.lower() for tag in entry.tags):
                        results.append(entry)
            else:
                for entry in memory_dict:
                    if hasattr(entry, 'tags') and any(query.lower() in tag.lower() for tag in entry.tags):
                        results.append(entry)
        
        # Ordenar por importancia y recencia
        results.sort(key=lambda x: (x.importance, x.timestamp), reverse=True)
        return results[:k]
    
    def _cleanup(self):
        """Limpieza de memoria para mantener capacidad"""
        if len(self.episodic) > self.capacity:
            self.episodic.sort(key=lambda x: x.importance)
            self.episodic = self.episodic[-self.capacity:]

# ============================================
# SISTEMA DE HERRAMIENTAS INTEGRADO
# ============================================
class MAGITools:
    """Caja de herramientas completa para MAGI"""
    
    def __init__(self, api_keys: Dict[str, str] = None):
        self.api_keys = api_keys or {}
        self.tools_registry = {
            ActionType.SEARCH_WEB.value: self.search_web,
            ActionType.ANALYZE_DATA.value: self.analyze_data,
            ActionType.EXECUTE_CODE.value: self.execute_code,
            ActionType.GENERATE_REPORT.value: self.generate_report,
            ActionType.SOLVE_DILEMMA.value: self.solve_dilemma,
            ActionType.SYSTEM_CONTROL.value: self.system_control,
            ActionType.COMPOSE_EMAIL.value: self.compose_email,
            ActionType.SCHEDULE_TASK.value: self.schedule_task,
        }
    
    def search_web(self, query: str, node_perspective: str = "neutral") -> Dict:
        """
        Búsqueda web simulada (en producción usar SerpAPI/Tavily)
        """
        # Simulación de búsqueda especializada
        search_results = {
            "MELCHIOR": [
                {"title": "Scientific Analysis", "url": "https://scholar.google.com/...", "relevance": 0.95},
                {"title": "Data Repository", "url": "https://arxiv.org/...", "relevance": 0.88},
            ],
            "BALTHASAR": [
                {"title": "Ethical Framework Analysis", "url": "https://ethics.org/...", "relevance": 0.92},
                {"title": "Moral Implications Study", "url": "https://philosophy.edu/...", "relevance": 0.87},
            ],
            "CASPER": [
                {"title": "Practical Implementation Guide", "url": "https://practical.org/...", "relevance": 0.93},
                {"title": "Case Studies Database", "url": "https://casestudies.com/...", "relevance": 0.89},
            ]
        }
        
        return {
            "success": True,
            "results": search_results.get(node_perspective, search_results["MELCHIOR"]),
            "query": query,
            "timestamp": datetime.datetime.now().isoformat()
        }
    
    def analyze_data(self, data: Any, analysis_type: str = "statistical") -> Dict:
        """Análisis de datos con múltiples métodos"""
        analysis_methods = {
            "statistical": self._statistical_analysis,
            "pattern": self._pattern_recognition,
            "sentiment": self._sentiment_analysis,
            "trend": self._trend_analysis
        }
        
        if analysis_type in analysis_methods:
            result = analysis_methods[analysis_type](data)
        else:
            result = {"error": f"Unknown analysis type: {analysis_type}"}
        
        return {
            "success": True,
            "analysis_type": analysis_type,
            "result": result,
            "timestamp": datetime.datetime.now().isoformat()
        }
    
    def execute_code(self, code: str, language: str = "python", safe_mode: bool = True) -> Dict:
        """Ejecución segura de código en sandbox"""
        if safe_mode:
            # Verificaciones de seguridad
            dangerous_patterns = ['import os', 'import subprocess', '__import__', 'eval(', 'exec(']
            for pattern in dangerous_patterns:
                if pattern in code:
                    return {
                        "success": False,
                        "error": f"Security violation: '{pattern}' not allowed in safe mode",
                        "output": None
                    }
        
        try:
            # Crear sandbox temporal
            sandbox_globals = {
                'print': print,
                'len': len,
                'range': range,
                'list': list,
                'dict': dict,
                'str': str,
                'int': int,
                'float': float,
                'bool': bool,
                'sum': sum,
                'max': max,
                'min': min,
                'sorted': sorted
            }
            
            # Capturar output
            import io
            import sys
            old_stdout = sys.stdout
            sys.stdout = io.StringIO()
            
            exec(code, sandbox_globals)
            
            output = sys.stdout.getvalue()
            sys.stdout = old_stdout
            
            return {
                "success": True,
                "output": output,
                "language": language,
                "sandbox_globals": list(sandbox_globals.keys())
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "output": None
            }
    
    def generate_report(self, data: Dict, format_type: str = "pdf") -> bytes:
        """Generación de reportes en múltiples formatos"""
        if format_type == "pdf":
            return self._generate_pdf_report(data)
        elif format_type == "json":
            return json.dumps(data, indent=2).encode()
        elif format_type == "html":
            return self._generate_html_report(data)
        else:
            raise ValueError(f"Unsupported format: {format_type}")
    
    def solve_dilemma(self, dilemma: str, ethical_framework: str = "multi") -> Dict:
        """Resolución de dilemas con múltiples marcos éticos"""
        frameworks = {
            "utilitarian": self._utilitarian_analysis,
            "deontological": self._deontological_analysis,
            "virtue_ethics": self._virtue_ethics_analysis,
            "care_ethics": self._care_ethics_analysis
        }
        
        if ethical_framework == "multi":
            results = {}
            for name, framework_func in frameworks.items():
                results[name] = framework_func(dilemma)
            return self._synthesize_ethical_analysis(results)
        else:
            return frameworks.get(ethical_framework, lambda x: {"error": "Framework not found"})(dilemma)
    
    def system_control(self, command: str, safe_mode: bool = True) -> Dict:
        """Control del sistema operativo con sandbox"""
        safe_commands = {
            "get_time": lambda: datetime.datetime.now().isoformat(),
            "get_system_info": lambda: {
                "platform": os.name,
                "cwd": os.getcwd() if not safe_mode else "/sandbox/",
                "python_version": os.sys.version
            },
            "list_directory": lambda path=".": os.listdir(path) if not safe_mode else ["sandbox_file1.txt", "sandbox_file2.txt"],
            "create_file": lambda name, content: self._safe_file_create(name, content),
            "read_file": lambda name: self._safe_file_read(name)
        }
        
        if safe_mode and command not in safe_commands:
            return {
                "success": False,
                "error": f"Command '{command}' not allowed in safe mode",
                "result": None
            }
        
        try:
            if command in safe_commands:
                result = safe_commands[command]()
                return {"success": True, "result": result, "command": command}
        except Exception as e:
            return {"success": False, "error": str(e), "result": None}
    
    def compose_email(self, to: str, subject: str, body: str, node_perspective: str = "neutral") -> Dict:
        """Composición de emails con personalidad del nodo"""
        signatures = {
            "MELCHIOR": "\n\n-- \nMELCHIOR-1\nScience Module | MAGI System\n'Logic Prevails'",
            "BALTHASAR": "\n\n-- \nBALTHASAR-2\nMother Module | MAGI System\n'Protection Above All'",
            "CASPER": "\n\n-- \nCASPER-3\nWoman Module | MAGI System\n'Intuition Guides Action'"
        }
        
        full_body = body + signatures.get(node_perspective, signatures["MELCHIOR"])
        
        return {
            "success": True,
            "email": {
                "to": to,
                "subject": f"[MAGI-{node_perspective}] {subject}",
                "body": full_body,
                "timestamp": datetime.datetime.now().isoformat()
            }
        }
    
    def schedule_task(self, task: str, schedule_time: datetime.datetime, priority: int = 3) -> Dict:
        """Programación de tareas con prioridad"""
        return {
            "success": True,
            "task": task,
            "scheduled_for": schedule_time.isoformat(),
            "priority": priority,
            "task_id": hashlib.md5(f"{task}{schedule_time}".encode()).hexdigest()[:8]
        }
    
    # Métodos privados de análisis
    def _statistical_analysis(self, data):
        if isinstance(data, list) and all(isinstance(x, (int, float)) for x in data):
            return {
                "mean": sum(data) / len(data),
                "max": max(data),
                "min": min(data),
                "count": len(data)
            }
        return {"error": "Data must be numeric list"}
    
    def _pattern_recognition(self, data):
        return {"patterns": ["Pattern recognition simulation"], "confidence": 0.85}
    
    def _sentiment_analysis(self, text):
        positive_words = ['bueno', 'excelente', 'positivo', 'beneficioso']
        negative_words = ['malo', 'negativo', 'perjudicial', 'riesgo']
        
        text_lower = text.lower()
        pos_count = sum(1 for word in positive_words if word in text_lower)
        neg_count = sum(1 for word in negative_words if word in text_lower)
        
        if pos_count > neg_count:
            return {"sentiment": "positive", "score": 0.7}
        elif neg_count > pos_count:
            return {"sentiment": "negative", "score": -0.6}
        else:
            return {"sentiment": "neutral", "score": 0.0}
    
    def _trend_analysis(self, data):
        return {"trend": "stable", "confidence": 0.75}
    
    def _utilitarian_analysis(self, dilemma):
        return {"framework": "utilitarian", "decision": "APPROVED", "reasoning": "Greatest good for greatest number"}
    
    def _deontological_analysis(self, dilemma):
        return {"framework": "deontological", "decision": "DENIED", "reasoning": "Violates fundamental moral duties"}
    
    def _virtue_ethics_analysis(self, dilemma):
        return {"framework": "virtue_ethics", "decision": "NEEDS_MORE_DATA", "reasoning": "Requires character assessment"}
    
    def _care_ethics_analysis(self, dilemma):
        return {"framework": "care_ethics", "decision": "APPROVED", "reasoning": "Maintains relationships and responsibilities"}
    
    def _synthesize_ethical_analysis(self, results):
        approvals = sum(1 for r in results.values() if r.get("decision") == "APPROVED")
        return {
            "final_decision": "APPROVED" if approvals >= 2 else "DENIED",
            "framework_results": results,
            "confidence": approvals / len(results)
        }
    
    def _generate_pdf_report(self, data):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Courier", "B", 16)
        pdf.cell(190, 10, "MAGI SYSTEM v4.0 REPORT", ln=True, align='C')
        # Implementación completa de PDF aquí
        return pdf.output(dest='S').encode('latin-1', 'ignore')
    
    def _generate_html_report(self, data):
        html = f"<html><body><h1>MAGI Report</h1><pre>{json.dumps(data, indent=2)}</pre></body></html>"
        return html.encode()
    
    def _safe_file_create(self, name, content):
        with tempfile.NamedTemporaryFile(mode='w', delete=False, prefix='magi_') as f:
            f.write(content)
            return f.name
    
    def _safe_file_read(self, name):
        if name.startswith('magi_'):
            with open(name, 'r') as f:
                return f.read()
        return "Access denied: Not a MAGI file"

# ============================================
# SISTEMA DE VOZ AVANZADO (Simulación)
# ============================================
class MAGIVoice:
    """Sistema de síntesis y reconocimiento de voz"""
    
    def __init__(self):
        self.voices = {vp.name: vp.value for vp in VoiceProfile}
        self.current_voice = VoiceProfile.SYSTEM_VOICE
    
    def text_to_speech(self, text: str, voice_profile: VoiceProfile = None) -> Dict:
        """Simulación de TTS (en producción usar OpenAI TTS)"""
        if voice_profile is None:
            voice_profile = self.current_voice
        
        voice_config = self.voices.get(voice_profile.name, self.voices["SYSTEM_VOICE"])
        
        # Simulación de generación de audio
        audio_data = {
            "text": text,
            "voice": voice_config["voice"],
            "speed": voice_config["speed"],
            "pitch": voice_config["pitch"],
            "duration_seconds": len(text) * 0.05 / voice_config["speed"],
            "audio_base64": base64.b64encode(text.encode()).decode()  # Simulación
        }
        
        return audio_data
    
    def speech_to_text(self, audio_data: bytes) -> Dict:
        """Simulación de STT (en producción usar Whisper)"""
        # Simulación de reconocimiento
        return {
            "text": base64.b64decode(audio_data).decode(),
            "confidence": 0.95,
            "language": "es"
        }
    
    def speak_node_message(self, node: NodeType, message: str) -> Dict:
        """Cada nodo habla con su propia voz"""
        voice_mapping = {
            NodeType.MELCHIOR: VoiceProfile.MELCHIOR_VOICE,
            NodeType.BALTHASAR: VoiceProfile.BALTHASAR_VOICE,
            NodeType.CASPER: VoiceProfile.CASPER_VOICE,
            NodeType.INTEGRATED: VoiceProfile.SYSTEM_VOICE
        }
        
        return self.text_to_speech(message, voice_mapping.get(node))

# ============================================
# SISTEMA DE DEBATE
# ============================================
MODELO = "openai/gpt-oss-120b"

NODOS = {
    "MELCHIOR": {"temp": 0.3,
                 "rol": "la científica: lógica, evidencia, riesgos medibles"},
    "BALTHASAR": {"temp": 0.5,
                  "rol": "la madre: ética, protección de las personas, a quién se daña"},
    "CASPER": {"temp": 0.7,
               "rol": "la mujer: intuición, deseo, interés propio y viabilidad práctica"},
}

KANJI = {"APROBADO": "承 認", "RECHAZADO": "否 定", "ABSTENCION": "保 留"}


def color_voto(estado: str) -> str:
    return {"承 認": "#00FFC8", "否 定": "#FF0000", "保 留": "#FFCC00"}.get(estado, "#888888")


def clase_voto(estado: str) -> str:
    return {"承 認": "status-approved", "否 定": "status-denied"}.get(estado, "")


def seguro(texto: str) -> str:
    """Evita que texto externo se interprete como HTML"""
    return html.escape(texto).replace("\n", "<br>")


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


def pdf_a_bytes(pdf) -> bytes:
    """Funciona con fpdf (antiguo) y con fpdf2"""
    salida = pdf.output(dest="S")
    return salida.encode("latin-1", "ignore") if isinstance(salida, str) else bytes(salida)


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
# ============================================
# INICIALIZACIÓN DE SESIÓN MEJORADA
# ============================================
if "history" not in st.session_state:
    st.session_state.history = []

if "toxicity_level" not in st.session_state:
    st.session_state.toxicity_level = 30

if "magi_states" not in st.session_state:
    st.session_state.magi_states = {n: "待 機" for n in NODOS}
if "magi_responses" not in st.session_state:
    st.session_state.magi_responses = {
        "MELCHIOR": "",
        "BALTHASAR": "", 
        "CASPER": "",
        "FINAL": "",
        "DILEMA": ""
    }

if "magi_memory" not in st.session_state:
    st.session_state.magi_memory = MAGIMemory()

if "magi_tools" not in st.session_state:
    st.session_state.magi_tools = MAGITools()

if "magi_voice" not in st.session_state:
    st.session_state.magi_voice = MAGIVoice()

if "real_decisions" not in st.session_state:
    st.session_state.real_decisions = {}

# ============================================
# ESTILOS CSS - MAGI ORIGINAL + MEJORAS v4.0
# ============================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700;900&family=VT323&display=swap');

/* ============================================
   FONDO PRINCIPAL - ESTILO EVANGELION ORIGINAL
   ============================================ */
.stApp {
    background-color: #000000 !important;
    color: #FF6600 !important;  /* NARANJA CARACTERÍSTICO */
    font-family: 'VT323', 'Share Tech Mono', monospace !important;
    font-size: 1.1em !important;
}

/* EFECTO CRT MÁS PRONUNCIADO - NARANJA */
.stApp::before {
    content: "";
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: 
        linear-gradient(rgba(255, 102, 0, 0.03) 1px, transparent 1px),  /* NARANJA */
        linear-gradient(90deg, rgba(255, 102, 0, 0.03) 1px, transparent 1px);  /* NARANJA */
    background-size: 3px 3px;
    pointer-events: none;
    z-index: 0;
    animation: scan 8s linear infinite;
}

@keyframes scan {
    0% { transform: translateY(-100%); }
    100% { transform: translateY(100%); }
}

/* EFECTO DE PARPADEO DEL CURSOR */
@keyframes blink {
    0%, 100% { opacity: 1; }
    50% { opacity: 0; }
}

/* GLITCH DIGITAL OCASIONAL */
@keyframes glitch {
    0% { transform: translate(0); }
    20% { transform: translate(-1px, 1px); }
    40% { transform: translate(-1px, -1px); }
    60% { transform: translate(1px, 1px); }
    80% { transform: translate(1px, -1px); }
    100% { transform: translate(0); }
}

/* CONTENIDO PRINCIPAL */
[data-testid="stAppViewContainer"],
[data-testid="stAppViewBlockContainer"],
.main-content,
.stAppViewContainer {
    position: relative !important;
    z-index: 1 !important;
    background: rgba(0, 0, 0, 0.85) !important;
    border: 1px solid #FF6600 !important;  /* NARANJA */
    margin: 10px !important;
    padding: 15px !important;
}

/* ============================================
   TÍTULOS AL ESTILO EVANGELION - NARANJA
   ============================================ */
h1, h2, h3, h4, h5, h6,
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3,
.stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {
    font-family: 'Orbitron', sans-serif !important;
    color: #FF6600 !important;  /* NARANJA */
    text-shadow: 0 0 5px #FF6600 !important;  /* NARANJA */
    border-bottom: 1px solid #FF6600 !important;  /* NARANJA */
    padding-bottom: 5px !important;
    margin-bottom: 15px !important;
    letter-spacing: 1px !important;
}

/* ============================================
   HEXÁGONOS MAGI - ESTILO EVANGELION ORIGINAL
   ============================================ */
.magi-hexagon {
    background: rgba(0, 20, 0, 0.8) !important;
    border: 2px solid #FF6600 !important;  /* NARANJA */
    border-radius: 0 !important;
    clip-path: polygon(25% 0%, 75% 0%, 100% 50%, 75% 100%, 25% 100%, 0% 50%) !important;
    padding: 20px !important;
    margin: 10px !important;
    text-align: center !important;
    box-shadow: 
        inset 0 0 10px rgba(255, 102, 0, 0.3),  /* NARANJA */
        0 0 15px rgba(255, 102, 0, 0.2) !important;  /* NARANJA */
    position: relative !important;
    z-index: 2 !important;
}

.magi-name {
    color: #FF6600 !important;  /* NARANJA */
    font-size: 1.3em !important;
    font-weight: bold !important;
    margin-bottom: 5px !important;
    text-transform: uppercase !important;
    letter-spacing: 2px !important;
}

.magi-status {
    font-size: 2.5em !important;
    font-family: 'MS Gothic', 'MS Mincho', monospace !important;
    margin-top: 15px !important;
    font-weight: bold !important;
}

/* ============================================
   COLORES APROBADO Y DENEGADO - ORIGINALES
   ============================================ */
.status-approved {
    color: #00FFC8 !important;  /* CIAN ORIGINAL */
    text-shadow: 0 0 10px rgba(0, 255, 200, 0.7) !important;
    animation: blink 2s infinite;
}

.status-denied {
    color: #FF0000 !important;  /* ROJO ORIGINAL */
    text-shadow: 0 0 10px rgba(255, 0, 0, 0.7) !important;
    animation: blink 1s infinite;
}

/* ============================================
   PANEL DE DECISIÓN - ESTILO MILITAR
   ============================================ */
.decision-panel {
    background: rgba(0, 10, 0, 0.9) !important;
    border: 2px solid #FF6600 !important;  /* NARANJA */
    padding: 20px !important;
    margin: 20px 0 !important;
    position: relative !important;
    z-index: 2 !important;
}

.decision-panel::before {
    content: ">";
    position: absolute;
    left: 10px;
    top: 50%;
    transform: translateY(-50%);
    color: #FF6600;  /* NARANJA */
    animation: blink 1s infinite;
    font-size: 1.5em;
}

.decision-text {
    font-size: 2.5em !important;
    font-weight: bold !important;
    text-align: center !important;
    letter-spacing: 3px !important;
    color: inherit !important;
}

.decision-approved {
    border-color: #00FFC8 !important;  /* CIAN ORIGINAL */
    background: rgba(0, 255, 200, 0.15) !important;
    box-shadow: 0 0 20px rgba(0, 255, 200, 0.3) !important;
}

.decision-denied {
    border-color: #FF0000 !important;  /* ROJO ORIGINAL */
    background: rgba(255, 0, 0, 0.15) !important;
    box-shadow: 0 0 20px rgba(255, 0, 0, 0.3) !important;
}

/* ============================================
   TARJETAS DE RESPUESTA - ESTILO TERMINAL
   ============================================ */
.response-card {
    background: rgba(0, 5, 0, 0.9) !important;
    border: 1px solid #FF6600 !important;  /* NARANJA */
    border-left: 4px solid #FF6600 !important;  /* NARANJA */
    margin: 10px 0 !important;
    padding: 15px !important;
    position: relative !important;
    z-index: 2 !important;
    min-height: 200px !important;
}

.response-card::before {
    content: ">> ";
    color: #FF6600;  /* NARANJA */
    font-weight: bold;
    position: absolute;
    left: 5px;
    top: 15px;
}

.response-title {
    color: #FF6600 !important;  /* NARANJA */
    border-bottom: 1px dashed #FF6600 !important;  /* NARANJA */
    padding-bottom: 5px !important;
    margin-bottom: 10px !important;
    font-size: 1.2em !important;
    font-weight: bold !important;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.response-content {
    color: #FF6600 !important;  /* NARANJA */
    font-family: 'Share Tech Mono', monospace !important;
    line-height: 1.6 !important;
    white-space: pre-wrap !important;
    font-size: 0.95em !important;
}

/* ============================================
   COLORES ESPECÍFICOS PARA CADA MAGI - ORIGINALES
   ============================================ */
.melchior-card {
    border-left-color: #00CCFF !important;  /* CIAN ORIGINAL */
}

.balthasar-card {
    border-left-color: #00FFAA !important;  /* VERDE AZULADO ORIGINAL */
}

.casper-card {
    border-left-color: #FF6600 !important;  /* NARANJA ORIGINAL */
}

.final-card {
    border-left-color: #FF0000 !important;  /* ROJO ORIGINAL */
    background: rgba(20, 0, 0, 0.9) !important;
}

/* ============================================
   SECCIÓN DE DESCARGA
   ============================================ */
.download-section {
    background: rgba(0, 20, 0, 0.9) !important;
    border: 2px solid #FF6600 !important;  /* NARANJA */
    padding: 20px !important;
    margin: 20px 0 !important;
    border-left: 6px solid #FF0000 !important;  /* ROJO ORIGINAL */
    position: relative !important;
    z-index: 2 !important;
}

.download-title {
    color: #FF0000 !important;  /* ROJO ORIGINAL */
    font-size: 1.5em !important;
    font-weight: bold !important;
    text-align: center !important;
    margin-bottom: 15px !important;
    text-transform: uppercase !important;
}

.download-instruction {
    color: #FF6600 !important;  /* NARANJA */
    font-size: 1.1em !important;
    text-align: center !important;
    margin-bottom: 20px !important;
    padding: 10px !important;
    background: rgba(0, 0, 0, 0.3) !important;
}

/* ============================================
   BOTONES - ESTILO INTERFAZ MILITAR
   ============================================ */
.stButton > button {
    background: rgba(0, 20, 0, 0.8) !important;
    border: 1px solid #FF6600 !important;  /* NARANJA */
    color: #FF6600 !important;  /* NARANJA */
    font-family: 'VT323', monospace !important;
    font-size: 1.2em !important;
    border-radius: 0 !important;
    padding: 10px 20px !important;
    transition: all 0.2s !important;
    position: relative !important;
    z-index: 2 !important;
}

.stButton > button:hover {
    background: #FF6600 !important;  /* NARANJA */
    color: #000000 !important;
    box-shadow: 0 0 10px #FF6600 !important;  /* NARANJA */
}

/* ============================================
   INPUTS - ESTILO TERMINAL
   ============================================ */
.stTextInput > div > div > input,
.stChatInput > div > div > textarea {
    background: rgba(0, 10, 0, 0.9) !important;
    border: 1px solid #FF6600 !important;  /* NARANJA */
    color: #FF6600 !important;  /* NARANJA */
    font-family: 'Share Tech Mono', monospace !important;
    border-radius: 0 !important;
    padding: 10px !important;
    position: relative !important;
    z-index: 2 !important;
}

/* ============================================
   LÍNEAS DECORATIVAS - NARANJA
   ============================================ */
.deco-line {
    height: 1px;
    background: linear-gradient(90deg, 
        transparent, 
        #FF6600,  /* NARANJA */
        #FF6600,  /* NARANJA */
        transparent);
    margin: 20px 0;
    opacity: 0.7;
    position: relative;
    z-index: 2;
}

/* ============================================
   SCROLLBAR ESTILIZADO - NARANJA
   ============================================ */
::-webkit-scrollbar {
    width: 6px;
}

::-webkit-scrollbar-track {
    background: rgba(0, 20, 0, 0.5);
}

::-webkit-scrollbar-thumb {
    background: #FF6600 !important;  /* NARANJA */
}

/* ============================================
   EFECTO DE TEXTO TIPO MÁQUINA DE ESCRIBIR - NARANJA
   ============================================ */
.typewriter {
    overflow: hidden;
    border-right: .15em solid #FF6600;  /* NARANJA */
    white-space: nowrap;
    margin: 0 auto;
    letter-spacing: .15em;
    animation: 
        typing 3.5s steps(40, end),
        blink-caret .75s step-end infinite;
}

@keyframes typing {
    from { width: 0 }
    to { width: 100% }
}

@keyframes blink-caret {
    from, to { border-color: transparent }
    50% { border-color: #FF6600; }  /* NARANJA */
}

/* ============================================
   SIDEBAR ESTILO EVANGELION - NARANJA
   ============================================ */
[data-testid="stSidebar"] {
    background-color: #000000 !important;
    border-right: 2px solid #FF6600 !important;  /* NARANJA */
}

[data-testid="stSidebar"] * {
    color: #FF6600 !important;  /* NARANJA */
}

/* ============================================
   MENSAJES DE ESTADO
   ============================================ */
.stSuccess {
    background-color: rgba(255, 102, 0, 0.1) !important;  /* NARANJA */
    border: 1px solid #FF6600 !important;  /* NARANJA */
    color: #FF6600 !important;  /* NARANJA */
}

.stWarning {
    background-color: rgba(255, 204, 0, 0.1) !important;
    border: 1px solid #FFCC00 !important;
    color: #FFCC00 !important;
}

.stError {
    background-color: rgba(255, 0, 0, 0.1) !important;
    border: 1px solid #FF0000 !important;
    color: #FF0000 !important;
}

.stInfo {
    background-color: rgba(0, 204, 255, 0.1) !important;
    border: 1px solid #00CCFF !important;
    color: #00CCFF !important;
}

/* ============================================
   EFECTO DE ENTRADA DEL SISTEMA
   ============================================ */
.system-boot {
    animation: boot-sequence 3s ease-out;
}

@keyframes boot-sequence {
    0% { opacity: 0; transform: translateY(-20px); }
    100% { opacity: 1; transform: translateY(0); }
}

/* ============================================
   NUEVOS ESTILOS PARA v4.0 (HERRAMIENTAS)
   ============================================ */

/* PANEL DE HERRAMIENTAS DEL ASISTENTE */
.assistant-panel {
    background: rgba(0, 10, 20, 0.95) !important;
    border: 1px solid #00CCFF !important;
    border-left: 4px solid #00CCFF !important;
    padding: 20px !important;
    margin: 15px 0 !important;
    position: relative !important;
    z-index: 2 !important;
}

.assistant-panel::before {
    content: "[ASSISTANT]";
    position: absolute;
    top: -10px;
    left: 10px;
    background: #000000;
    color: #00CCFF;
    padding: 0 10px;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.8em;
}

/* TARJETAS DE HERRAMIENTAS */
.tool-card {
    background: rgba(0, 15, 0, 0.9) !important;
    border: 1px solid #FF6600 !important;
    border-left: 4px solid #00FFAA !important;
    padding: 15px !important;
    margin: 10px 0 !important;
    transition: all 0.3s ease !important;
}

.tool-card:hover {
    background: rgba(0, 25, 0, 0.9) !important;
    border-left-width: 8px !important;
    box-shadow: 0 0 20px rgba(0, 255, 170, 0.2) !important;
}

/* BARRA DE PROGRESO ESTILO EVANGELION */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #00FFC8, #00FFAA, #FF6600) !important;
}

/* NOTIFICACIONES DEL SISTEMA */
.magi-notification {
    background: rgba(0, 0, 0, 0.95) !important;
    border: 2px solid #FF6600 !important;
    border-left: 6px solid #00FFC8 !important;
    padding: 15px 25px !important;
    margin: 15px 0 !important;
    animation: slideIn 0.5s ease-out;
    position: relative !important;
    z-index: 2 !important;
}

@keyframes slideIn {
    from { transform: translateX(-20px); opacity: 0; }
    to { transform: translateX(0); opacity: 1; }
}

/* INDICADOR DE VOZ ACTIVA */
.voice-active {
    border: 2px solid #00FFC8 !important;
    animation: pulse 1.5s infinite !important;
    box-shadow: 0 0 20px rgba(0, 255, 200, 0.5) !important;
}

@keyframes pulse {
    0%, 100% { box-shadow: 0 0 10px rgba(0, 255, 200, 0.3); }
    50% { box-shadow: 0 0 30px rgba(0, 255, 200, 0.7); }
}

/* PESTAÑAS DE HERRAMIENTAS */
.stTabs [data-baseweb="tab-list"] {
    background-color: #000000 !important;
    border-bottom: 2px solid #FF6600 !important;
}

.stTabs [data-baseweb="tab"] {
    color: #FF6600 !important;
    font-family: 'Share Tech Mono', monospace !important;
    background-color: transparent !important;
}

.stTabs [aria-selected="true"] {
    background-color: rgba(255, 102, 0, 0.2) !important;
    border-bottom: 2px solid #FF6600 !important;
}

/* MÉTRICAS DEL SISTEMA */
[data-testid="stMetric"] {
    background: rgba(0, 10, 0, 0.8) !important;
    border: 1px solid #FF6600 !important;
    padding: 10px !important;
}

[data-testid="stMetric"] label {
    color: #FF6600 !important;
    font-family: 'Share Tech Mono', monospace !important;
}

[data-testid="stMetric"] div {
    color: #00FFC8 !important;
}

/* EXPANDERS */
.stExpander {
    background: rgba(0, 10, 0, 0.8) !important;
    border: 1px solid #FF6600 !important;
}

.stExpander summary {
    color: #FF6600 !important;
    font-family: 'Orbitron', sans-serif !important;
}

/* SLIDER */
.stSlider > div > div > div > div {
    background-color: #FF6600 !important;
}

/* SELECTBOX */
.stSelectbox > div > div {
    background-color: rgba(0, 10, 0, 0.9) !important;
    color: #FF6600 !important;
    border: 1px solid #FF6600 !important;
}

/* RESPONSIVE DESIGN */
@media (max-width: 768px) {
    .magi-hexagon {
        margin: 10px 5px !important;
        padding: 15px !important;
    }
    
    .stButton > button {
        font-size: 1em !important;
        padding: 8px 16px !important;
    }
    
    .decision-text {
        font-size: 2em !important;
    }
}

/* EFECTO HOLOGRÁFICO PARA PANELES IMPORTANTES */
.holographic {
    background: 
        linear-gradient(135deg, 
            rgba(0, 20, 30, 0.9) 0%, 
            rgba(0, 40, 50, 0.8) 50%, 
            rgba(0, 20, 30, 0.9) 100%) !important;
    border: 1px solid rgba(0, 204, 255, 0.5) !important;
    box-shadow: 
        0 0 20px rgba(0, 204, 255, 0.2),
        inset 0 0 20px rgba(0, 204, 255, 0.1) !important;
}

/* TEXTO GLITCH PARA ALERTAS */
.glitch-text {
    animation: glitch 0.3s infinite;
    color: #FF0000 !important;
    text-shadow: 
        2px 2px 0 #FF6600,
        -2px -2px 0 #00CCFF !important;
}

/* CÓDIGO Y LOGS */
code, pre {
    background: rgba(0, 0, 0, 0.9) !important;
    color: #00FFC8 !important;
    border: 1px solid #00FFC8 !important;
    font-family: 'Share Tech Mono', monospace !important;
    padding: 2px 6px !important;
}
</style>
""", unsafe_allow_html=True)

# ============================================
# FUNCIONES AUXILIARES MEJORADAS
# ============================================
def limpiar_texto_para_pdf(texto: str, max_length: int = 5000) -> str:
    """Versión mejorada de limpieza de texto"""
    if not texto:
        return ""
    
    reemplazos = {
        'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u',
        'Á': 'A', 'É': 'E', 'Í': 'I', 'Ó': 'O', 'Ú': 'U',
        'ñ': 'n', 'Ñ': 'N',
        '¿': '?', '¡': '!',
    }
    
    for char, repl in reemplazos.items():
        texto = texto.replace(char, repl)
    
    try:
        texto = unicodedata.normalize('NFKD', texto)
        texto = texto.encode('ascii', 'ignore').decode('ascii')
    except:
        texto = ''.join(c if 32 <= ord(c) < 127 else '?' for c in texto)
    
    return texto[:max_length]

def texto_pdf(texto: str) -> str:
    """Conserva tildes, ñ y ¿; sustituye los signos que la fuente no tiene"""
    for raro, simple in {"\u2014": "-", "\u2013": "-", "\u2011": "-", "\u201c": '"', "\u201d": '"',
                         "\u2018": "'", "\u2019": "'", "\u2026": "...", "\u2022": "-",
                         "\u202f": " "}.items():
        texto = texto.replace(raro, simple)
    return texto.encode("latin-1", "replace").decode("latin-1")


NEGRO, NARANJA, ROJO, TINTA = (12, 8, 4), (232, 106, 0), (185, 20, 20), (30, 30, 30)
COLOR_VOTO_PDF = {"APROBADO": (0, 125, 100), "RECHAZADO": ROJO, "ABSTENCION": (170, 125, 0)}


class ExpedienteMAGI(FPDF):
    """Informe con encabezado y pie en todas las páginas. Compatible con fpdf y fpdf2."""
    codigo = ""

    def emblema(self, x, y, r):
        """Emblema propio: un hexágono con tres nodos enlazados"""
        hexagono = [(x + r, y), (x + r / 2, y + r * .87), (x - r / 2, y + r * .87),
                    (x - r, y), (x - r / 2, y - r * .87), (x + r / 2, y - r * .87)]
        self.set_draw_color(*NARANJA)
        self.set_line_width(.9)
        for i in range(6):
            self.line(*hexagono[i], *hexagono[(i + 1) % 6])
        self.set_line_width(.5)
        self.set_fill_color(*NARANJA)
        for dx in (-.5, 0, .5):
            self.line(x, y - r * .45, x + dx * r, y + r * .35)
            self.rect(x + dx * r - 1.1, y + r * .35 - 1.1, 2.2, 2.2, "F")
        self.rect(x - 1.4, y - r * .45 - 1.4, 2.8, 2.8, "F")

    def rotulo(self, x, y, w, h, texto, tamano, color, fondo=None, alinear="L", estilo="B"):
        self.set_xy(x, y)
        self.set_font("Courier", estilo, tamano)
        self.set_text_color(*color)
        if fondo:
            self.set_fill_color(*fondo)
        self.cell(w, h, texto_pdf(texto), 0, 0, alinear, bool(fondo))

    def franja(self, y):
        self.set_fill_color(*NARANJA)
        self.rect(10, y, 190, 3, "F")
        self.set_draw_color(*NEGRO)
        self.set_line_width(1.6)
        for x in range(12, 198, 7):
            self.line(x, y + 3, x + 3, y)

    def header(self):
        self.set_fill_color(*NEGRO)
        self.rect(10, 8, 190, 26, "F")
        self.emblema(24, 21, 10)
        self.rotulo(40, 13, 100, 8, "MAGI SYSTEM", 22, NARANJA)
        self.rotulo(40, 22, 100, 6, "INFORME DE DELIBERACIÓN", 10, (255, 190, 110))
        self.set_draw_color(*ROJO)
        self.set_line_width(.8)
        self.rect(148, 14, 46, 14)
        self.rotulo(148, 15.5, 46, 6, "CLASIFICADO", 13, (255, 70, 60), alinear="C")
        self.rotulo(148, 22, 46, 4, "NIVEL AAA", 8, (255, 70, 60), alinear="C")
        self.franja(35)
        self.set_xy(10, 44)

    def footer(self):
        self.set_draw_color(*NARANJA)
        self.set_line_width(.4)
        self.line(10, 282, 200, 282)
        self.rotulo(10, 284, 130, 5, f"{self.codigo}  //  USO INTERNO DEL PROYECTO MAGI",
                    8, (110, 110, 110), estilo="")
        self.rotulo(140, 284, 60, 5, f"HOJA {self.page_no()} DE {{nb}}", 8, (110, 110, 110),
                    alinear="R", estilo="")

    def seccion(self, numero, titulo, derecha="", color=NARANJA):
        if self.get_y() > 250:
            self.add_page()
        y = self.get_y() + 3
        self.set_fill_color(*color)
        self.rect(10, y, 4, 8, "F")
        self.rotulo(15, y, 185, 8, f" {numero}  {titulo}", 11, (255, 255, 255), fondo=NEGRO)
        if derecha:
            self.rotulo(150, y + 1, 48, 6, derecha, 10, (255, 255, 255), fondo=color, alinear="C")
        self.set_xy(10, y + 11)

    def parrafo(self, texto):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*TINTA)
        self.set_x(15)
        self.multi_cell(180, 5.2, texto_pdf(texto))


def crear_pdf_evangelion_mejorado(dilema: str, m: str, b: str, c: str, final: str,
                                  votes: Dict, confidence: float) -> bytes:
    pdf = ExpedienteMAGI()
    pdf.codigo = "MAGI-" + hashlib.md5(dilema.encode()).hexdigest()[:8].upper()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(True, 20)
    pdf.add_page()

    resultado = st.session_state.get("final_decision")
    veredicto, color = {"APPROVED": ("APROBADO", COLOR_VOTO_PDF["APROBADO"]),
                        "DENIED": ("RECHAZADO", ROJO)}.get(resultado, ("SIN CONSENSO", (170, 125, 0)))

    # Ficha del expediente
    pdf.set_draw_color(*NEGRO)
    pdf.set_line_width(.3)
    ficha = [("EXPEDIENTE", pdf.codigo), ("EMISIÓN", f"{datetime.datetime.now():%Y-%m-%d  %H:%M}"),
             ("CONFIANZA", f"{confidence:.0%}"), ("PROTOCOLO", "MAYORÍA 2 DE 3")]
    y = pdf.get_y()
    for i, (clave, valor) in enumerate(ficha):
        x, fila = 10 + (i % 2) * 95, y + (i // 2) * 8
        pdf.rect(x, fila, 95, 8)
        pdf.rotulo(x + .3, fila + .3, 32, 7.4, f" {clave}", 9, (255, 255, 255), fondo=NEGRO)
        pdf.rotulo(x + 35, fila, 58, 8, valor, 10, TINTA)

    # Matriz de votos
    y += 21
    for i, nombre in enumerate(("MELCHIOR", "BALTHASAR", "CASPER")):
        voto = votes.get(nombre, "ABSTENCION")
        x = 10 + i * 64.5
        pdf.set_draw_color(*COLOR_VOTO_PDF[voto])
        pdf.set_line_width(.8)
        pdf.rect(x, y, 61, 18)
        pdf.rotulo(x, y + 2, 61, 5, f"{nombre}-{i + 1}", 10, TINTA, alinear="C")
        pdf.rotulo(x + 2, y + 9, 57, 7, voto, 13, (255, 255, 255),
                   fondo=COLOR_VOTO_PDF[voto], alinear="C")
    pdf.rotulo(10, y + 22, 190, 12, f"RESOLUCIÓN DEL SISTEMA: {veredicto}", 16, (255, 255, 255),
               fondo=color, alinear="C")
    pdf.set_xy(10, y + 36)

    pdf.seccion("01", "CONSULTA PRESENTADA")
    pdf.parrafo(dilema)
    nodos = [("MELCHIOR-1 // CIENCIA", "MELCHIOR", m), ("BALTHASAR-2 // ÉTICA", "BALTHASAR", b),
             ("CASPER-3 // INTUICIÓN", "CASPER", c)]
    for i, (titulo, nombre, contenido) in enumerate(nodos, start=2):
        voto = votes.get(nombre, "ABSTENCION")
        pdf.seccion(f"0{i}", titulo, voto, COLOR_VOTO_PDF[voto])
        pdf.parrafo(contenido)
    pdf.seccion("05", "RESOLUCIÓN FINAL", veredicto, color)
    pdf.parrafo(final)

    pdf.ln(6)
    pdf.set_x(10)
    pdf.set_font("Courier", "B", 9)
    pdf.set_text_color(110, 110, 110)
    pdf.cell(190, 6, "*** FIN DEL INFORME ***", 0, 0, "C")
    return pdf_a_bytes(pdf)

def mostrar_secuencia_boot_mejorada():
    """Secuencia de arranque más dramática"""
    boot_messages = [
        ("> INITIATING MAGI SYSTEM v4.0 BOOT SEQUENCE...", 0.3),
        ("> QUANTUM NEURO-LINK ESTABLISHED...", 0.4),
        ("> TRIUMVIRATE SYNCHRONIZATION AT 99.97%...", 0.3),
        ("> LOADING MEMORY MATRICES...", 0.2),
        ("> INITIALIZING TOOL SYSTEMS...", 0.3),
        ("> MELCHIOR-1: ONLINE [SCIENCE MODULE ACTIVE]", 0.4),
        ("> BALTHASAR-2: ONLINE [MOTHER MODULE ACTIVE]", 0.4),
        ("> CASPER-3: ONLINE [WOMAN MODULE ACTIVE]", 0.4),
        ("> DEBATE SYSTEM: ARMED", 0.2),
        ("> VOICE INTERFACE: CALIBRATED", 0.3),
        ("> ALL SYSTEMS NOMINAL. AWAITING INPUT.", 0.5)
    ]
    
    placeholder = st.empty()
    for msg, delay in boot_messages:
        placeholder.markdown(f"""
        <div style='color:#FF6600; font-family:"Share Tech Mono"; margin:8px 0; 
                    text-shadow: 0 0 10px rgba(255,102,0,0.5);'>
            {msg}
        </div>
        """, unsafe_allow_html=True)
        time.sleep(delay)
    
    time.sleep(1)
    placeholder.empty()

# ============================================
# INTERFAZ PRINCIPAL MEJORADA
# ============================================

# Boot sequence
if "boot_shown" not in st.session_state:
    st.session_state.boot_shown = True
    mostrar_secuencia_boot_mejorada()

# Header mejorado
st.markdown("""
<h1 style='text-align: center; font-size: 3em; text-shadow: 0 0 20px #FF6600;'>
    ⬢ MAGI SYSTEM v4.0: AWAKENING
</h1>
<h3 style='text-align: center; color: #FF0000; text-shadow: 0 0 15px #FF0000;'>
    SUPERCOMPUTING CENTER - CLASSIFIED LEVEL AAA
</h3>
""", unsafe_allow_html=True)

# Panel de estado mejorado
col_status1, col_status2, col_status3, col_status4 = st.columns(4)
with col_status1:
    st.metric("SYNC RATE", "99.97%", "0.02%")
with col_status2:
    st.metric("TOXICITY", f"{st.session_state.toxicity_level}%", f"{random.randint(-5, 5)}%")
with col_status3:
    st.metric("MEMORY LOAD", f"{random.randint(30, 70)}%", f"{random.randint(-10, 10)}%")
with col_status4:
    st.metric("DECISIONS", f"{len(st.session_state.history)}", f"+{random.randint(0, 3)}")

st.markdown('<div class="deco-line"></div>', unsafe_allow_html=True)

# CONSOLA TÁCTICA: tres canales de deliberación y un contador de votos
estado_mel, estado_bal, estado_cas = (st.session_state.magi_states[n] for n in NODOS)

decision, decision_color = {
    "APPROVED": ("APPROVED", "#00FFC8"),
    "DENIED": ("DENIED", "#FF3030"),
    "UNCERTAIN": ("SIN CONSENSO", "#FFCC00"),
    None: ("EN ESPERA", "#FF8800"),
}[st.session_state.get("final_decision")]


def canal(numero: int, nombre: str) -> str:
    estado = st.session_state.magi_states[nombre]
    confianza = st.session_state.real_decisions.get(nombre, {}).get("confianza", 0)
    color = color_voto(estado) if estado != "待 機" else "#FF8800"
    barras = "".join(f'<i class="{"on" if i < round(confianza * 20) else ""}"></i>'
                     for i in range(20))
    return (f'<div class="canal" style="--c:{color}">'
            f'<div class="num">0{numero}</div>'
            f'<div><div class="nom">{nombre}</div><div class="rol">{ROLES[nombre]}</div></div>'
            f'<div class="medidor"><div class="barras">{barras}</div>'
            f'<div class="pct">CONFIANZA {confianza:.0%}</div></div>'
            f'<div class="voto">{estado}</div></div>')


ROLES = {"MELCHIOR": "CIENCIA // DATOS", "BALTHASAR": "ÉTICA // PROTECCIÓN",
         "CASPER": "INTUICIÓN // PRÁCTICA"}

lamparas = "".join(f'<b style="--c:{color_voto(e) if e != "待 機" else "#442200"}"></b>'
                   for e in st.session_state.magi_states.values())

st.markdown("""<style>
.consola{border:2px solid #FF8800;background:#080400;padding:14px;position:relative;z-index:2;
 clip-path:polygon(18px 0,100% 0,100% calc(100% - 18px),calc(100% - 18px) 100%,0 100%,0 18px)}
.cinta{height:10px;background:repeating-linear-gradient(135deg,#FF8800 0 12px,#000 12px 24px)}
.titulo{display:flex;justify-content:space-between;color:#FF8800;font-family:'Share Tech Mono',monospace;
 letter-spacing:3px;margin:10px 0}
.canal{display:grid;grid-template-columns:64px 1.3fr 2fr 120px;gap:14px;align-items:center;
 border:1px solid var(--c);border-left:10px solid var(--c);margin:8px 0;padding:10px 14px;
 font-family:'Share Tech Mono',monospace;box-shadow:inset 0 0 25px color-mix(in srgb,var(--c) 18%,transparent)}
.num{font:900 2rem 'Orbitron',sans-serif;color:var(--c)}
.nom{font:700 1.3rem 'Orbitron',sans-serif;color:#FFB000;letter-spacing:3px}
.rol,.pct{color:#B87020;font-size:.8rem;letter-spacing:2px}
.barras{display:flex;gap:3px;height:22px}.barras i{flex:1;background:#2a1600}.barras i.on{background:var(--c)}
.voto{font-size:2rem;text-align:center;color:#000;background:var(--c);padding:4px;white-space:nowrap}
.resultado{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;
 border-top:2px solid #FF8800;margin-top:12px;padding-top:12px}
.lamparas b{display:inline-block;width:34px;height:14px;margin-right:6px;background:var(--c);box-shadow:0 0 10px var(--c)}
.fallo{font:900 2.4rem 'Orbitron',sans-serif;letter-spacing:6px}
@media(max-width:768px){.canal{grid-template-columns:44px 1fr 100px}.medidor{grid-column:1/-1;order:5}}
</style>""", unsafe_allow_html=True)

st.markdown(
    '<div class="consola"><div class="cinta"></div>'
    '<div class="titulo"><span>MAGI // CONSEJO DE DELIBERACIÓN</span><span>MAYORÍA 2 DE 3</span></div>'
    + "".join(canal(i, n) for i, n in enumerate(NODOS, start=1))
    + f'<div class="resultado"><div class="lamparas">{lamparas}</div>'
    f'<div class="fallo" style="color:{decision_color}">{decision}</div></div></div>',
    unsafe_allow_html=True)

st.markdown('<div class="deco-line"></div>', unsafe_allow_html=True)

# Los tres nodos escriben a la vez; la resolución empieza cuando terminan
escritos = {n: escribir(st.session_state.magi_responses[n]) for n in NODOS}
resolucion, _ = escribir(st.session_state.magi_responses["FINAL"],
                         max(fin for _, fin in escritos.values()))

# Mostrar respuestas anteriores si existen
if any(st.session_state.magi_responses.values()):
    with st.expander("COMPLETE DELIBERATION RECORD", expanded=True):
        st.markdown("""
        <div style='color:#FF6600; font-family:"Share Tech Mono"; text-shadow: 0 0 10px rgba(255,102,0,0.3);'>
            >>> DELIBERATION RECORD ACCESSED <<<
            >>> DISPLAYING ALL NEURAL PATTERNS <<<
        </div>
        """, unsafe_allow_html=True)
    
    col_res1, col_res2, col_res3 = st.columns(3)
    
    with col_res1:
        if st.session_state.magi_responses["MELCHIOR"]:
            st.markdown(f"""
            <div class="response-card melchior-card">
                <div class="response-title">
                    <span style="font-size: 1.3em;">MELCHIOR-1</span>
                    <span style="color: {color_voto(estado_mel)}; font-size: 1.5em;">
                        {estado_mel}
                    </span>
                </div>
                <div class="response-content" style="font-size: 1.1em;">
                    {escritos["MELCHIOR"][0]}
                </div>
                <div style="color:#00CCFF; margin-top:10px; font-size:0.8em;">
                    ANALYSIS TYPE: SCIENTIFIC | TOKENS: {len(st.session_state.magi_responses['MELCHIOR'].split())}
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    with col_res2:
        if st.session_state.magi_responses["BALTHASAR"]:
            st.markdown(f"""
            <div class="response-card balthasar-card">
                <div class="response-title">
                    <span style="font-size: 1.3em;">BALTHASAR-2</span>
                    <span style="color: {color_voto(estado_bal)}; font-size: 1.5em;">
                        {estado_bal}
                    </span>
                </div>
                <div class="response-content" style="font-size: 1.1em;">
                    {escritos["BALTHASAR"][0]}
                </div>
                <div style="color:#00FFAA; margin-top:10px; font-size:0.8em;">
                    ANALYSIS TYPE: ETHICAL | TOKENS: {len(st.session_state.magi_responses['BALTHASAR'].split())}
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    with col_res3:
        if st.session_state.magi_responses["CASPER"]:
            st.markdown(f"""
            <div class="response-card casper-card">
                <div class="response-title">
                    <span style="font-size: 1.3em;">CASPER-3</span>
                    <span style="color: {color_voto(estado_cas)}; font-size: 1.5em;">
                        {estado_cas}
                    </span>
                </div>
                <div class="response-content" style="font-size: 1.1em;">
                    {escritos["CASPER"][0]}
                </div>
                <div style="color:#FF6600; margin-top:10px; font-size:0.8em;">
                    ANALYSIS TYPE: INTUITIVE | TOKENS: {len(st.session_state.magi_responses['CASPER'].split())}
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Resolución final mejorada
    if st.session_state.magi_responses["FINAL"]:
        st.markdown(f"""
        <div class="response-card final-card" >
            <div class="response-title">
                <span style="color: {decision_color}; font-size: 1.5em; letter-spacing: 3px;">
                    >>> FINAL RESOLUTION <<<
                </span>
                <span style="color: {decision_color}; font-size: 2em; font-weight: bold;">
                    {decision}
                </span>
            </div>
            <div class="response-content" style="font-size: 1.2em;">
                {resolucion}
            </div>
            <div style="color:#FF0000; margin-top:15px; font-size:0.9em; border-top: 1px solid #FF0000; padding-top:10px;">
                SYSTEM CONFIDENCE: {st.session_state.get('final_confidence', 0.85):.1%} | 
                DELIBERATION ROUNDS: 2
            </div>
        </div>
        """, unsafe_allow_html=True)

# Descarga del reporte: un solo botón
if st.session_state.magi_responses["FINAL"]:
    pdf_bytes = crear_pdf_evangelion_mejorado(
        st.session_state.magi_responses["DILEMA"],
        st.session_state.magi_responses["MELCHIOR"],
        st.session_state.magi_responses["BALTHASAR"],
        st.session_state.magi_responses["CASPER"],
        st.session_state.magi_responses["FINAL"],
        {n: v["voto"] for n, v in st.session_state.real_decisions.items()},
        st.session_state.get('final_confidence', 0.85)
    )
    
    st.download_button(
        label="CLASSIFIED REPORT  ·  DOWNLOAD PDF",
        data=pdf_bytes,
        file_name=f"MAGI_REPORT_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
        mime="application/pdf",
        key="descarga",
        use_container_width=True
    )

# Sidebar mejorado con herramientas de asistente
with st.sidebar:
    st.markdown("### SYSTEM ACCESS CONTROL")
    
    if "GROQ_API_KEY" in st.secrets:
        api_key = st.secrets["GROQ_API_KEY"]
        st.success("API KEY: ACTIVE")
    else:
        api_key = st.text_input("GROQ API KEY", type="password", key="api_key_input")
    
    if not api_key:
        st.warning("> ENTER API KEY TO INITIALIZE SYSTEM")
    
    st.markdown('<div class="deco-line"></div>', unsafe_allow_html=True)
    
    # Panel de herramientas del asistente
    st.markdown("### ASSISTANT TOOLS")
    
    tool_tabs = st.tabs(["SYSTEM", "EMAIL", "TASKS"])
    
    with tool_tabs[0]:
        st.markdown("**System Control**")
        sys_command = st.selectbox("Command:", ["get_time", "get_system_info", "list_directory"])
        
        if st.button("Execute Command", use_container_width=True):
            with st.spinner("Executing..."):
                result = st.session_state.magi_tools.system_control(sys_command, safe_mode=True)
                st.json(result)
    
    with tool_tabs[1]:
        st.markdown("**Email Composer**")
        email_to = st.text_input("To:", key="email_to")
        email_subject = st.text_input("Subject:", key="email_subject")
        email_body = st.text_area("Body:", key="email_body")
        email_node = st.selectbox("From:", ["MELCHIOR", "BALTHASAR", "CASPER"])
        
        if st.button("Compose Email", use_container_width=True):
            with st.spinner("Composing..."):
                email = st.session_state.magi_tools.compose_email(email_to, email_subject, email_body, email_node)
                st.json(email)
    
    with tool_tabs[2]:
        st.markdown("**Task Scheduler**")
        task_desc = st.text_input("Task description:", key="task_desc")
        task_priority = st.slider("Priority:", 1, 5, 3)
        task_time = st.time_input("Schedule time:", datetime.time(9, 0))
        
        if st.button("Schedule Task", use_container_width=True):
            with st.spinner("Scheduling..."):
                schedule_time = datetime.datetime.combine(datetime.date.today(), task_time)
                task = st.session_state.magi_tools.schedule_task(task_desc, schedule_time, task_priority)
                st.json(task)
    
    st.markdown('<div class="deco-line"></div>', unsafe_allow_html=True)
    
    # Historial mejorado
    st.markdown("### MISSION HISTORY")
    if st.session_state.history:
        for i, entry in enumerate(reversed(st.session_state.history[-10:])):
            with st.expander(f"MISSION {len(st.session_state.history)-i}: {entry.get('timestamp', 'UNKNOWN')}"):
                st.write(f"**Decision:** `{entry.get('decision', 'UNKNOWN')}`")
                st.write(f"**Confidence:** `{entry.get('confidence', 0.0):.1%}`")
    else:
        st.write("> No mission records in database")
    
    # Controles del sistema
    st.markdown('<div class="deco-line"></div>', unsafe_allow_html=True)
    st.markdown("### SYSTEM CONTROLS")
    
    col_btn1, col_btn2, col_btn3 = st.columns(3)
    with col_btn1:
        if st.button("UPDATE", use_container_width=True):
            st.session_state.toxicity_level = min(100, st.session_state.toxicity_level + random.randint(5, 15))
            st.rerun()
    with col_btn2:
        if st.button("CLEAR", use_container_width=True):
            st.session_state.history = []
            st.session_state.magi_memory = MAGIMemory()
            st.rerun()
    with col_btn3:
        if st.button("VOICE", use_container_width=True):
            st.session_state.voice_active = not st.session_state.get('voice_active', False)
            st.rerun()
    
    toxicity = st.slider("TOXICITY LEVEL", 0, 100, st.session_state.toxicity_level)
    st.session_state.toxicity_level = toxicity
    
    # Estado de voz
    if st.session_state.get('voice_active', False):
        st.markdown("""
        <div class="voice-active" style="padding:10px; text-align:center; margin-top:10px;">
            VOICE INTERFACE: ACTIVE
        </div>
        """, unsafe_allow_html=True)

# ============================================
# ESTILO SUAVE Y "VIVO" (se aplica al final para tener prioridad)
# ============================================
st.markdown("""<style>
.stApp::before{display:none!important}
header[data-testid="stHeader"]{background:#000!important;border:none!important}
.stExpander summary{background:#0d0700!important;border-radius:20px}.stExpander summary *{color:#FF8800!important}
.response-content{white-space:normal!important}
h1,h2,h3,.decision-text,.stApp [style*="text-shadow"]{text-shadow:none!important}
.stApp{-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
[data-testid="stAppViewContainer"],[data-testid="stAppViewBlockContainer"],.stAppViewContainer{border:none!important}
h1,h2,h3{border-bottom:none!important}
.consola{clip-path:none!important;border-radius:28px;border:1.5px solid rgba(255,136,0,.6);padding:20px}
.canal{border-radius:22px;border:1.5px solid var(--c)}
.voto{border-radius:16px}
.barras i{border-radius:6px}
.cinta{height:5px;border-radius:5px;background:linear-gradient(90deg,transparent,#FF8800,#FFD080,#FF8800,transparent);
 background-size:200% 100%;animation:fluir 4s linear infinite}
.response-card,.download-section,[data-testid="stMetric"],.stExpander,.stButton>button,
.stTextInput input,.stChatInput>div,.stTextArea textarea{border-radius:20px!important}
.response-card{border-width:1.5px!important}
.response-card::before{content:""!important;width:10px;height:10px;border-radius:50%;left:auto!important;
 right:14px;top:12px!important;background:#FFB000;animation:latido 1.6s ease-in-out infinite}
.canal,.consola,.response-card,[data-testid="stMetric"],.stExpander{animation:respirar 3.5s ease-in-out infinite!important}
.canal:nth-of-type(3){animation-delay:-1.2s!important}.canal:nth-of-type(4){animation-delay:-2.4s!important}
.num::after{content:"";display:block;width:8px;height:8px;border-radius:50%;background:var(--c);
 animation:latido 1.4s ease-in-out infinite}
.barras i.on{animation:latido 2.4s ease-in-out infinite}
.barras i.on:nth-child(3n){animation-delay:-.8s}.barras i.on:nth-child(3n+1){animation-delay:-1.6s}
.lamparas b{border-radius:10px;animation:latido 1.2s ease-in-out infinite}
.lamparas b:nth-child(2){animation-delay:-.4s}.lamparas b:nth-child(3){animation-delay:-.8s}
.w{opacity:0;animation:aparecer .25s ease-out forwards}
.voto{animation:sello 1.3s ease-in-out infinite}
.response-title span:last-child:not(:first-child){border:1.5px solid currentColor;border-radius:14px;
 padding:0 12px;animation:sello 1.3s ease-in-out infinite}
@keyframes sello{0%,100%{filter:brightness(1.15) drop-shadow(0 0 9px rgba(255,200,120,.55))}
 50%{filter:brightness(.6) drop-shadow(0 0 0 transparent)}}
.st-key-descarga button,.st-key-voz button,.st-key-consulta [data-testid="stChatInput"]>div{
 min-height:68px!important;border-radius:34px!important;border:1.5px solid #FF8800!important;
 background:#120900!important;animation:respirar 3s ease-in-out infinite}
.st-key-voz button [data-testid="stIconMaterial"]{font-size:1.8rem}
.st-key-descarga button,.st-key-voz button{color:#FFB000!important;letter-spacing:3px}
.st-key-descarga button:hover,.st-key-voz button:hover{background:#FF8800!important;color:#000!important}
.st-key-descarga button:hover *,.st-key-voz button:hover *{color:#000!important}
.st-key-consulta{border:1.5px solid rgba(255,136,0,.6)!important;border-radius:28px!important;
 background:#080400;padding:22px!important;animation:respirar 3.5s ease-in-out infinite}
.st-key-consulta [data-testid="stChatInput"]>div{display:flex;align-items:center;padding:0 14px!important}
.st-key-consulta [data-testid="stChatInput"] div{background:transparent!important;border-color:transparent}
.st-key-consulta textarea{border:none!important;background:transparent!important;color:#FFB000!important}
.st-key-consulta textarea::placeholder{color:#B87020!important}
.st-key-consulta [data-testid="stChatInput"]>div{justify-content:center!important}
.st-key-consulta [data-testid="stChatInput"]>div>div{width:100%;align-items:center!important;align-content:center}
.st-key-consulta [data-testid="stChatInputSubmitButton"]{border-radius:50%!important;align-self:center!important;position:static!important}
.consulta-titulo{display:flex;justify-content:center;align-items:center;gap:14px;color:#FFB000;
 font:700 1.5rem 'Orbitron',sans-serif;letter-spacing:5px;text-align:center}
.consulta-titulo i{width:11px;height:11px;border-radius:50%;background:#00FFC8;box-shadow:0 0 10px #00FFC8;
 animation:latido 1.4s ease-in-out infinite}
.consulta-ayuda{text-align:center;color:#B87020;margin:6px 0 10px}
/* identidad MAGI */
.stApp{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='56' height='97'%3E%3Cpath fill='none' stroke='%23ff8800' stroke-opacity='.09' d='M28 0v16L0 32v33l28 16 28-16V32L28 16M28 81v16'/%3E%3C/svg%3E")!important}
.consola .canal{position:relative}
.num{display:flex;align-items:center;justify-content:center;width:52px;height:58px;color:#000!important;
 background:var(--c);font-size:1.25rem;clip-path:polygon(50% 0,100% 25%,100% 75%,50% 100%,0 75%,0 25%)}
.num::after{display:none!important}
.canal+.canal::before{content:"";position:absolute;left:39px;top:-10px;width:2px;height:10px;background:#FF8800;
 box-shadow:0 0 8px #FF8800;animation:latido 1s ease-in-out infinite}
@keyframes aparecer{to{opacity:1}}
@keyframes latido{0%,100%{opacity:1}50%{opacity:.4}}
@keyframes respirar{0%,100%{box-shadow:0 0 6px rgba(255,136,0,.15)}50%{box-shadow:0 0 22px rgba(255,136,0,.45)}}
@keyframes fluir{to{background-position:-200% 0}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.w{opacity:1}}
</style>""", unsafe_allow_html=True)

# Sección de consulta
with st.container(border=True, key="consulta"):
    st.markdown('<div class="consulta-titulo"><i></i>ENTER CODE TO MAGI<i></i></div>'
                '<div class="consulta-ayuda">Escribe tu duda o problema. Los tres nodos lo deliberarán.</div>',
                unsafe_allow_html=True)
    entrada = st.chat_input("Enter code to MAGI...", key="query_input", accept_audio=True)

# Procesamiento principal mejorado con debate real
if entrada and api_key:

    # Limpiar el resultado anterior antes de deliberar
    reiniciar_deliberacion()

    try:
        client = Groq(api_key=api_key)
        magi = MAGIDebateSystem(client)
        dilema = entrada.text.strip()
        if entrada.audio:
            with st.spinner("Transcribiendo tu voz..."):
                texto = client.audio.transcriptions.create(
                    file=("voz.wav", entrada.audio.getvalue()), model="whisper-large-v3-turbo",
                    language="es", temperature=0.0).text
            dilema = f"{dilema} {texto.strip()}".strip()
        if not dilema:
            raise ValueError("No se entendió la grabación. Inténtalo otra vez.")
        st.session_state.magi_responses["DILEMA"] = dilema
        st.text(f"> QUERY RECEIVED: {dilema}")

        with st.status("MAGI DELIBERATION PROTOCOL v4.0", expanded=True) as status:
            progress_bar = st.progress(0)

            # Fase 1: voto independiente (ningún nodo ve a los otros)
            votos = {}
            for i, nombre in enumerate(NODOS, start=1):
                st.write(f"{nombre}: analizando...")
                votos[nombre] = magi.consultar_nodo(nombre, dilema)
                progress_bar.progress(i * 20)

            # Fase 2: debate cruzado (cada nodo critica a los otros dos)
            st.write("CROSS-EXAMINATION: debate entre nodos...")
            criticas = magi.debatir(votos, dilema)
            progress_bar.progress(80)

            # Fase 3: la decisión la calcula el código, no el modelo
            veredicto, confianza = decidir(votos)

            st.write("FINAL RESOLUTION: redactando...")
            final_resp = magi.sintetizar(dilema, votos, criticas, veredicto)
            progress_bar.progress(100)
            status.update(label=f"DELIBERATION COMPLETE - VERDICT: {veredicto.value}",
                          state="complete", expanded=False)

        for nombre, v in votos.items():
            st.session_state.magi_responses[nombre] = v["razon"]
            st.session_state.magi_states[nombre] = KANJI[v["voto"]]
            st.session_state.real_decisions[nombre] = v
        st.session_state.magi_responses["FINAL"] = final_resp
        st.session_state.magi_critiques = criticas
        st.session_state.final_decision = veredicto.value
        st.session_state.final_confidence = confianza

        st.session_state.magi_memory.store(
            f"decision_{datetime.datetime.now().timestamp()}",
            {"dilemma": dilema, "decision": veredicto.value, "magi_votes": votos},
            importance=0.9,
            tags=["decision", veredicto.value.lower()]
        )
        st.session_state.history.append({
            "dilema": dilema[:100],
            "decision": veredicto.value,
            "confidence": confianza,
            "timestamp": datetime.datetime.now().strftime("%H:%M:%S")
        })
        st.rerun()

    except Exception as e:
        # Sin respuestas inventadas: se muestra el error y no hay veredicto
        st.error(f"CRITICAL SYSTEM ERROR: {str(e)[:300]}")
# ============================================
# PANEL DE ASISTENTE VIRTUAL (NUEVO)
# ============================================
st.markdown('<div class="deco-line"></div>', unsafe_allow_html=True)

with st.expander("VIRTUAL ASSISTANT INTERFACE [NEW v4.0]", expanded=False):
    st.markdown("### RAPID ACTION COMMANDS")
    
    col_action1, col_action2, col_action3, col_action4 = st.columns(4)
    
    with col_action1:
        if st.button("ANALYZE DATA", use_container_width=True):
            test_data = [random.randint(1, 100) for _ in range(10)]
            analysis = st.session_state.magi_tools.analyze_data(test_data, "statistical")
            st.json(analysis)
    
    with col_action2:
        if st.button("SYSTEM STATUS", use_container_width=True):
            sys_info = st.session_state.magi_tools.system_control("get_system_info")
            st.json(sys_info)
            
        if st.button("RUN SANDBOX", use_container_width=True):
            code = "print('MAGI System Test')\nresult = sum([1,2,3,4,5])\nprint(f'Sum: {result}')"
            exec_result = st.session_state.magi_tools.execute_code(code)
            st.json(exec_result)
    
    with col_action3:
        if st.button("DRAFT EMAIL", use_container_width=True):
            email = st.session_state.magi_tools.compose_email(
                "commander@nerv.org", 
                "MAGI Status Report", 
                "All systems operational. Deliberation matrix nominal."
            )
            st.json(email)
            
        if st.button("PLAN TASK", use_container_width=True):
            task = st.session_state.magi_tools.schedule_task(
                "System diagnostic check",
                datetime.datetime.now() + datetime.timedelta(hours=1),
                5
            )
            st.json(task)
    
    with col_action4:
        if st.button("MEMORY STATUS", use_container_width=True):
            memory_size = len(st.session_state.magi_memory.short_term) + \
                         len(st.session_state.magi_memory.episodic) + \
                         len(st.session_state.magi_memory.long_term)
            st.metric("Total Memories", memory_size)
            
        if st.button("RESET VOICE", use_container_width=True):
            st.session_state.voice_active = False
            st.success("Voice system reset")

# ============================================
# FOOTER MEJORADO
# ============================================
st.markdown('<div class="deco-line"></div>', unsafe_allow_html=True)
st.markdown(f"""
<div style='color:#888; font-family:"Share Tech Mono"; text-align:center; font-size:0.85em; padding:20px;'>
    <strong>MAGI SYSTEM v4.0 AWAKENING</strong> | NERV COMMAND - AUTHORIZED ACCESS ONLY
    <br>ALL DELIBERATIONS CLASSIFIED: TOP SECRET // NOFORN
    <br>UNAUTHORIZED ACCESS WILL TRIGGER TERMINAL COUNTERMEASURES
    <br>© {datetime.datetime.now().year} MAGI PROJECT - ALL RIGHTS RESERVED
    <br><span style="color:#FF0000;">SYSTEM STATUS: FULLY OPERATIONAL | UPTIME: {random.randint(1000, 9999)} HOURS</span>
</div>
""", unsafe_allow_html=True)
