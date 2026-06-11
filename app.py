"""
Interfaz de Usuario - Agente de Retail Electrónico
Streamlit con barra lateral de memoria en tiempo real
Diseño futurista con glassmorphism y tema oscuro
"""

import streamlit as st
from agent import ejecutar_agente, extraer_memoria, get_provider_info
import re

# ==========================================
# CONFIGURACIÓN DE PÁGINA
# ==========================================
st.set_page_config(
    page_title="Agente de Retail - Asistente Virtual",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# ESTILOS PERSONALIZADOS - TEMA FUTURISTA
# ==========================================
st.markdown("""
<style>
    /* ============================================
       IMPORTS & VARIABLES
       ============================================ */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

    :root {
        --bg-primary: #06060c;
        --bg-secondary: #0e0e18;
        --bg-elevated: #16162a;
        --bg-glass: rgba(255, 255, 255, 0.025);
        --bg-glass-hover: rgba(255, 255, 255, 0.05);
        --border-glass: rgba(255, 255, 255, 0.06);
        --border-glow: rgba(99, 102, 241, 0.25);
        --accent-primary: #6366f1;
        --accent-secondary: #818cf8;
        --accent-cyan: #22d3ee;
        --accent-emerald: #10b981;
        --accent-glow: rgba(99, 102, 241, 0.15);
        --text-primary: #f1f5f9;
        --text-secondary: #94a3b8;
        --text-muted: #64748b;
        --danger: #ef4444;
        --success: #10b981;
        --radius-sm: 8px;
        --radius-md: 12px;
        --radius-lg: 16px;
        --radius-xl: 24px;
        --shadow-glow: 0 0 40px rgba(99, 102, 241, 0.08);
        --transition-fast: 150ms cubic-bezier(0.16, 1, 0.3, 1);
        --transition-smooth: 300ms cubic-bezier(0.16, 1, 0.3, 1);
        --transition-spring: 500ms cubic-bezier(0.34, 1.56, 0.64, 1);
    }

    /* ============================================
       GLOBAL RESET & BASE
       ============================================ */
    .stApp {
        background: var(--bg-primary) !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }

    .stApp > header {
        background: transparent !important;
    }

    .main .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 2rem !important;
        max-width: 900px !important;
    }

    /* Ambient background */
    .stApp::before {
        content: '';
        position: fixed;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background:
            radial-gradient(ellipse 600px 400px at 20% 30%, rgba(99, 102, 241, 0.06) 0%, transparent 70%),
            radial-gradient(ellipse 500px 350px at 80% 60%, rgba(34, 211, 238, 0.04) 0%, transparent 70%),
            radial-gradient(ellipse 400px 300px at 50% 80%, rgba(16, 185, 129, 0.03) 0%, transparent 70%);
        pointer-events: none;
        z-index: 0;
        animation: ambient-drift 20s ease-in-out infinite alternate;
    }

    @keyframes ambient-drift {
        0% { transform: translate(0, 0) rotate(0deg); }
        100% { transform: translate(-30px, 20px) rotate(2deg); }
    }

    .stApp > div:first-child {
        position: relative;
        z-index: 1;
    }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 5px; height: 5px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: rgba(99, 102, 241, 0.25); border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(99, 102, 241, 0.4); }

    /* ============================================
       HEADER - PREMIUM GRADIENT
       ============================================ */
    .main-header {
        text-align: center;
        padding: 2.8rem 2rem 2.2rem;
        background: linear-gradient(160deg,
            rgba(99, 102, 241, 0.12) 0%,
            rgba(34, 211, 238, 0.06) 40%,
            rgba(16, 185, 129, 0.03) 70%,
            transparent 100%);
        border: 1px solid var(--border-glass);
        border-radius: var(--radius-xl);
        margin-bottom: 2rem;
        position: relative;
        overflow: hidden;
        backdrop-filter: blur(30px);
        -webkit-backdrop-filter: blur(30px);
        box-shadow: var(--shadow-glow);
    }

    .main-header::before {
        content: '';
        position: absolute;
        top: 0;
        left: 50%;
        transform: translateX(-50%);
        width: 250px;
        height: 2px;
        background: linear-gradient(90deg, transparent, var(--accent-primary), var(--accent-cyan), transparent);
        animation: shimmer 3s ease-in-out infinite;
    }

    @keyframes shimmer {
        0%, 100% { opacity: 0.5; width: 250px; }
        50% { opacity: 1; width: 350px; }
    }

    .main-header::after {
        content: '';
        position: absolute;
        bottom: 0;
        left: 50%;
        transform: translateX(-50%);
        width: 400px;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(99, 102, 241, 0.2), transparent);
    }

    .header-icon {
        font-size: 2.2rem;
        display: block;
        margin-bottom: 0.5rem;
        filter: drop-shadow(0 0 20px rgba(99, 102, 241, 0.5));
        animation: float 4s ease-in-out infinite;
    }

    @keyframes float {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-4px); }
    }

    .main-header h1 {
        font-size: 1.8rem !important;
        font-weight: 800 !important;
        color: var(--text-primary) !important;
        margin: 0 !important;
        letter-spacing: -0.03em;
        background: linear-gradient(135deg, #f1f5f9 0%, #818cf8 45%, #22d3ee 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        line-height: 1.3;
    }

    .main-header p {
        font-size: 0.9rem !important;
        color: var(--text-secondary) !important;
        margin-top: 0.6rem !important;
        font-weight: 400 !important;
        letter-spacing: 0.03em;
    }

    /* ============================================
       SIDEBAR - GLASSMORPHISM
       ============================================ */
    section[data-testid="stSidebar"] {
        background: var(--bg-secondary) !important;
        border-right: 1px solid var(--border-glass) !important;
    }

    section[data-testid="stSidebar"] > div {
        padding-top: 1rem !important;
        padding-left: 0.5rem !important;
        padding-right: 0.5rem !important;
    }

    .sidebar-title {
        font-size: 1rem !important;
        font-weight: 700 !important;
        color: var(--text-primary) !important;
        padding: 0.6rem 0.75rem;
        margin-bottom: 0.5rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        letter-spacing: -0.01em;
    }

    .sidebar-title .icon {
        font-size: 1.1rem;
        filter: drop-shadow(0 0 8px rgba(99, 102, 241, 0.5));
    }

    /* Status Badge */
    .status-badge {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.5rem;
        padding: 0.55rem 0.75rem;
        background: rgba(16, 185, 129, 0.08);
        border: 1px solid rgba(16, 185, 129, 0.15);
        border-radius: var(--radius-md);
        color: var(--accent-emerald);
        font-size: 0.75rem;
        font-weight: 500;
        margin: 0.25rem 0 0.75rem 0;
        letter-spacing: 0.01em;
    }

    .status-dot {
        width: 7px;
        height: 7px;
        background: var(--accent-emerald);
        border-radius: 50%;
        box-shadow: 0 0 8px var(--accent-emerald);
        animation: pulse-glow 2s ease-in-out infinite;
        flex-shrink: 0;
    }

    @keyframes pulse-glow {
        0%, 100% { opacity: 1; box-shadow: 0 0 6px var(--accent-emerald); }
        50% { opacity: 0.5; box-shadow: 0 0 14px var(--accent-emerald); }
    }

    /* Memory Cards */
    .memory-card {
        background: var(--bg-glass);
        border: 1px solid var(--border-glass);
        border-radius: var(--radius-md);
        padding: 0.7rem 0.85rem;
        margin-bottom: 0.5rem;
        transition: all var(--transition-smooth);
        position: relative;
        overflow: hidden;
    }

    .memory-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 2.5px;
        height: 100%;
        background: linear-gradient(180deg, var(--accent-primary), var(--accent-cyan));
        opacity: 0.5;
        border-radius: 0 2px 2px 0;
    }

    .memory-card:hover {
        background: var(--bg-glass-hover);
        border-color: rgba(99, 102, 241, 0.15);
        transform: translateX(2px);
    }

    .memory-label {
        font-size: 0.65rem !important;
        font-weight: 600 !important;
        color: var(--text-muted) !important;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-bottom: 0.25rem !important;
    }

    .memory-value {
        font-size: 0.8rem !important;
        color: var(--text-primary) !important;
        font-weight: 500 !important;
        font-family: 'JetBrains Mono', monospace;
    }

    .memory-empty {
        font-size: 0.75rem !important;
        color: var(--text-muted) !important;
        opacity: 0.6;
    }

    /* Base Button */
    .stButton > button {
        background: var(--bg-glass) !important;
        color: var(--text-primary) !important;
        border: 1px solid var(--border-glass) !important;
        border-radius: var(--radius-md) !important;
        font-size: 0.78rem !important;
        font-weight: 500 !important;
        padding: 0.5rem 0.75rem !important;
        transition: all var(--transition-fast) !important;
        width: 100% !important;
        cursor: pointer !important;
    }

    .stButton > button:hover {
        background: var(--bg-glass-hover) !important;
        border-color: rgba(99, 102, 241, 0.2) !important;
        color: var(--text-primary) !important;
    }

    /* Danger button in sidebar (clear conversation) */
    section[data-testid="stSidebar"] .stButton > button {
        background: rgba(239, 68, 68, 0.08) !important;
        color: var(--danger) !important;
        border: 1px solid rgba(239, 68, 68, 0.15) !important;
    }

    section[data-testid="stSidebar"] .stButton > button:hover {
        background: rgba(239, 68, 68, 0.15) !important;
        border-color: rgba(239, 68, 68, 0.3) !important;
        box-shadow: 0 0 20px rgba(239, 68, 68, 0.1);
        color: var(--danger) !important;
    }

    /* Sidebar Info */
    .sidebar-info {
        background: var(--bg-glass);
        border: 1px solid var(--border-glass);
        border-radius: var(--radius-md);
        padding: 0.85rem;
        margin-top: 0.25rem;
    }

    .sidebar-info p {
        font-size: 0.7rem !important;
        color: var(--text-muted) !important;
        line-height: 1.7 !important;
        margin: 0.15rem 0 !important;
    }

    .sidebar-info strong {
        color: var(--text-secondary) !important;
        font-weight: 500 !important;
    }

    /* ============================================
       CHAT MESSAGES
       ============================================ */
    .stChatMessage {
        background: transparent !important;
        border: none !important;
        padding: 0.4rem 0 !important;
    }

    /* User message */
    div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-user"]) .stMarkdown {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.12), rgba(99, 102, 241, 0.06));
        border: 1px solid rgba(99, 102, 241, 0.12);
        border-radius: var(--radius-lg) var(--radius-lg) 6px var(--radius-lg);
        padding: 0.75rem 1rem;
    }

    /* Assistant message */
    div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-assistant"]) .stMarkdown {
        background: var(--bg-glass);
        border: 1px solid var(--border-glass);
        border-radius: var(--radius-lg) var(--radius-lg) var(--radius-lg) 6px;
        padding: 0.75rem 1rem;
    }

    /* Avatars */
    div[data-testid="chatAvatarIcon-user"],
    div[data-testid="chatAvatarIcon-assistant"] {
        background: var(--bg-elevated) !important;
        border: 1px solid var(--border-glass) !important;
    }

    /* Chat input */
    div[data-testid="stChatInput"] {
        background: var(--bg-secondary) !important;
        border: 1px solid var(--border-glass) !important;
        border-radius: var(--radius-lg) !important;
        transition: all var(--transition-fast) !important;
    }

    div[data-testid="stChatInput"]:focus-within {
        border-color: rgba(99, 102, 241, 0.35) !important;
        box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.08), 0 0 30px rgba(99, 102, 241, 0.05) !important;
    }

    div[data-testid="stChatInput"] textarea {
        color: var(--text-primary) !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 0.88rem !important;
    }

    div[data-testid="stChatInput"] textarea::placeholder {
        color: var(--text-muted) !important;
    }

    /* ============================================
       WELCOME SCREEN
       ============================================ */
    .welcome-container {
        text-align: center;
        padding: 2rem 1rem 0;
    }

    .welcome-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.35rem 0.9rem;
        background: rgba(99, 102, 241, 0.08);
        border: 1px solid rgba(99, 102, 241, 0.15);
        border-radius: 100px;
        font-size: 0.7rem;
        font-weight: 500;
        color: var(--accent-secondary);
        letter-spacing: 0.03em;
        margin-bottom: 1.25rem;
    }

    .welcome-title {
        font-size: 2.2rem !important;
        font-weight: 800 !important;
        color: var(--text-primary) !important;
        margin: 0 0 0.75rem 0 !important;
        letter-spacing: -0.03em;
        line-height: 1.2;
        text-align: center;
    }

    .welcome-title .gradient-text {
        background: linear-gradient(135deg, #818cf8, #22d3ee);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    .welcome-subtitle {
        font-size: 0.95rem !important;
        color: var(--text-secondary) !important;
        margin: 0 auto 2rem auto !important;
        max-width: 480px;
        line-height: 1.65;
        text-align: center;
    }

    /* Feature Cards */
    .feature-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 0.75rem;
        max-width: 560px;
        margin: 0 auto 2rem auto;
    }

    .feature-card {
        background: var(--bg-glass);
        border: 1px solid var(--border-glass);
        border-radius: var(--radius-lg);
        padding: 1.1rem 1rem;
        text-align: left;
        transition: all var(--transition-smooth);
        cursor: default;
        position: relative;
        overflow: hidden;
    }

    .feature-card::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.06), transparent);
    }

    .feature-card:hover {
        background: var(--bg-glass-hover);
        border-color: rgba(99, 102, 241, 0.2);
        transform: translateY(-3px);
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.3), 0 0 40px rgba(99, 102, 241, 0.05);
    }

    .feature-icon {
        font-size: 1.4rem;
        margin-bottom: 0.5rem;
        display: block;
    }

    .feature-title {
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        color: var(--text-primary) !important;
        margin: 0 0 0.2rem 0 !important;
    }

    .feature-desc {
        font-size: 0.7rem !important;
        color: var(--text-muted) !important;
        margin: 0 !important;
        line-height: 1.5;
    }

    /* Example Buttons Section */
    .examples-section {
        text-align: center;
        margin-top: 0.5rem;
    }

    .examples-title {
        font-size: 0.7rem !important;
        font-weight: 600 !important;
        color: var(--text-muted) !important;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-bottom: 0.75rem !important;
        text-align: center;
    }

    /* Style for example buttons container */
    .example-buttons-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 0.5rem;
        max-width: 560px;
        margin: 0 auto;
    }

    /* Example buttons in welcome screen (targeted by container) */
    .main .block-container .stButton > button {
        font-size: 0.72rem !important;
        font-weight: 400 !important;
        padding: 0.6rem 0.75rem !important;
        text-align: left !important;
        white-space: normal !important;
        height: auto !important;
        min-height: 44px !important;
        line-height: 1.4 !important;
        color: var(--text-secondary) !important;
    }

    .main .block-container .stButton > button:hover {
        background: rgba(99, 102, 241, 0.08) !important;
        border-color: rgba(99, 102, 241, 0.25) !important;
        color: var(--text-primary) !important;
        transform: translateY(-1px);
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.08);
    }

    .main .block-container .stButton > button:active {
        transform: translateY(0) scale(0.98);
    }

    /* ============================================
       ANIMATIONS
       ============================================ */
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(15px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }

    .animate-in {
        animation: fadeInUp 0.5s cubic-bezier(0.16, 1, 0.3, 1) both;
    }

    .animate-in-delay-1 { animation-delay: 0.1s; }
    .animate-in-delay-2 { animation-delay: 0.2s; }
    .animate-in-delay-3 { animation-delay: 0.3s; }

    /* ============================================
       DIVIDERS
       ============================================ */
    hr {
        border: none !important;
        height: 1px !important;
        background: var(--border-glass) !important;
        margin: 0.6rem 0 !important;
    }

    /* ============================================
       STREAMLIT OVERRIDES
       ============================================ */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    header {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
    }
    header .stDeployButton {
        display: none !important;
    }

    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: var(--text-primary) !important;
    }

    .stMarkdown p {
        color: var(--text-primary) !important;
        line-height: 1.65 !important;
    }

    .stMarkdown strong {
        color: var(--text-primary) !important;
    }

    .stMarkdown em {
        color: var(--text-secondary) !important;
    }

    .stMarkdown code {
        background: rgba(99, 102, 241, 0.1) !important;
        color: var(--accent-secondary) !important;
        padding: 0.15rem 0.4rem !important;
        border-radius: 4px !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 0.82em !important;
    }

    .stSpinner > div {
        border-color: var(--accent-primary) transparent transparent transparent !important;
    }

    /* Selection */
    ::selection {
        background: rgba(99, 102, 241, 0.3);
        color: var(--text-primary);
    }

    /* ============================================
       RESPONSIVE
       ============================================ */
    @media (max-width: 768px) {
        .main-header h1 { font-size: 1.4rem !important; }
        .main-header { padding: 2rem 1rem 1.5rem; }
        .feature-grid { grid-template-columns: 1fr; max-width: 300px; }
        .welcome-title { font-size: 1.6rem !important; }
        .example-buttons-grid { grid-template-columns: 1fr; }
    }
</style>
""", unsafe_allow_html=True)


def formatear_respuesta(respuesta: str) -> str:
    """
    Mejora el formato de la respuesta para Streamlit.
    """
    # Resaltar precios
    respuesta = re.sub(
        r'\$([\d,\.]+)',
        r'💰 **$\1**',
        respuesta
    )
    
    # Resaltar IDs de productos
    respuesta = re.sub(
        r'(LAP-\d+|TV-\d+|CEL-\d+)',
        r'🔖 `\1`',
        respuesta
    )
    
    # Resaltar números de pedido
    respuesta = re.sub(
        r'(ORD-\d{4}-\d+)',
        r'📦 `\1`',
        respuesta
    )
    
    # Resaltar tickets
    respuesta = re.sub(
        r'(TKT-\d+)',
        r'🎫 `\1`',
        respuesta
    )
    
    # Resaltar estados
    estados = {
        "En tránsito": "🚚 **En tránsito**",
        "Entregado": "✅ **Entregado**",
        "vigente": "✅ **vigente**",
        "vencida": "❌ **vencida**"
    }
    
    for estado, formato in estados.items():
        respuesta = respuesta.replace(estado, formato)
    
    return respuesta

# ==========================================
# INICIALIZACIÓN DE ESTADO DE SESIÓN
# ==========================================
if "messages" not in st.session_state:
    st.session_state.messages = []

if "memoria" not in st.session_state:
    st.session_state.memoria = {
        "nombre": None,
        "presupuesto": None,
        "productos_consultados": [],
        "ultimo_pedido": None
    }

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

# ==========================================
# BARRA LATERAL - MEMORIA DEL AGENTE
# ==========================================
with st.sidebar:
    st.markdown(
        '<div class="sidebar-title">'
        '<span class="icon">⚡</span> Agente de Retail'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="status-badge">'
        '<span class="status-dot"></span> Sistema Activo'
        '</div>',
        unsafe_allow_html=True
    )

    # Nombre del cliente
    if st.session_state.memoria["nombre"]:
        card_html = (
            '<div class="memory-card">'
            '<div class="memory-label">👤 Cliente</div>'
            f'<div class="memory-value">{st.session_state.memoria["nombre"]}</div>'
            '</div>'
        )
    else:
        card_html = (
            '<div class="memory-card">'
            '<div class="memory-label">👤 Cliente</div>'
            '<div class="memory-empty">Sin identificar</div>'
            '</div>'
        )
    st.markdown(card_html, unsafe_allow_html=True)

    # Presupuesto
    if st.session_state.memoria["presupuesto"]:
        card_html = (
            '<div class="memory-card">'
            '<div class="memory-label">💰 Presupuesto</div>'
            f'<div class="memory-value">{st.session_state.memoria["presupuesto"]}</div>'
            '</div>'
        )
    else:
        card_html = (
            '<div class="memory-card">'
            '<div class="memory-label">💰 Presupuesto</div>'
            '<div class="memory-empty">No especificado</div>'
            '</div>'
        )
    st.markdown(card_html, unsafe_allow_html=True)

    # Productos consultados
    if st.session_state.memoria["productos_consultados"]:
        productos_str = ", ".join(st.session_state.memoria["productos_consultados"])
        card_html = (
            '<div class="memory-card">'
            '<div class="memory-label">📦 Productos</div>'
            f'<div class="memory-value">{productos_str}</div>'
            '</div>'
        )
    else:
        card_html = (
            '<div class="memory-card">'
            '<div class="memory-label">📦 Productos</div>'
            '<div class="memory-empty">Ninguno aún</div>'
            '</div>'
        )
    st.markdown(card_html, unsafe_allow_html=True)

    # Último pedido
    if st.session_state.memoria["ultimo_pedido"]:
        card_html = (
            '<div class="memory-card">'
            '<div class="memory-label">🆔 Último Pedido</div>'
            f'<div class="memory-value">{st.session_state.memoria["ultimo_pedido"]}</div>'
            '</div>'
        )
    else:
        card_html = (
            '<div class="memory-card">'
            '<div class="memory-label">🆔 Último Pedido</div>'
            '<div class="memory-empty">No consultado</div>'
            '</div>'
        )
    st.markdown(card_html, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("🗑 Limpiar Conversación", use_container_width=True):
        st.session_state.messages = []
        st.session_state.memoria = {
            "nombre": None,
            "presupuesto": None,
            "productos_consultados": [],
            "ultimo_pedido": None
        }
        st.rerun()

    provider = get_provider_info()
    st.markdown(
        '<div class="sidebar-info">'
        f'<p><strong>Modelo:</strong> {provider["name"]}</p>'
        '<p><strong>Framework:</strong> LangChain</p>'
        '<p><strong>Interface:</strong> Streamlit</p>'
        '</div>',
        unsafe_allow_html=True
    )

# ==========================================
# PROMPT PENDIENTE (de example buttons)
# ==========================================
pending_prompt = st.session_state.pending_prompt
st.session_state.pending_prompt = None

# ==========================================
# ÁREA PRINCIPAL - CHAT
# ==========================================

# Header
st.markdown(
    '<div class="main-header">'
    '<span class="header-icon">⚡</span>'
    '<h1>Agente de Retail Electrónico</h1>'
    '<p>Asistente Virtual Inteligente</p>'
    '</div>',
    unsafe_allow_html=True
)

# Mostrar historial de mensajes
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Input del usuario
chat_prompt = st.chat_input("¿En qué puedo ayudarte hoy?")

# Determinar origen del prompt (pending > chat input)
prompt = pending_prompt or chat_prompt

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Procesando..."):
            try:
                respuesta = ejecutar_agente(prompt, st.session_state.messages[:-1])
            except Exception as e:
                respuesta = f"❌ Ocurrió un error al procesar tu solicitud: {e}"
            st.markdown(formatear_respuesta(respuesta))

    st.session_state.messages.append({"role": "assistant", "content": respuesta})

    memoria_actualizada = extraer_memoria(st.session_state.messages)

    productos_en_respuesta = re.findall(r'(LAP-\d+|TV-\d+|CEL-\d+)', respuesta)
    if productos_en_respuesta:
        for prod in productos_en_respuesta:
            if prod not in st.session_state.memoria["productos_consultados"]:
                st.session_state.memoria["productos_consultados"].append(prod)

    pedidos_en_respuesta = re.findall(r'ORD-\d{4}-\d+', respuesta)
    if pedidos_en_respuesta:
        st.session_state.memoria["ultimo_pedido"] = pedidos_en_respuesta[-1]

    if memoria_actualizada["nombre"]:
        st.session_state.memoria["nombre"] = memoria_actualizada["nombre"]
    if memoria_actualizada["presupuesto"]:
        st.session_state.memoria["presupuesto"] = memoria_actualizada["presupuesto"]

    for prod in memoria_actualizada["productos_consultados"]:
        if prod not in st.session_state.memoria["productos_consultados"]:
            st.session_state.memoria["productos_consultados"].append(prod)

    if memoria_actualizada["ultimo_pedido"] and not pedidos_en_respuesta:
        st.session_state.memoria["ultimo_pedido"] = memoria_actualizada["ultimo_pedido"]

    st.rerun()

# ==========================================
# PANTALLA DE BIENVENIDA
# ==========================================
if len(st.session_state.messages) == 0:
    # Welcome content
    st.markdown(
        '<div class="welcome-container animate-in">'
        f'<div class="welcome-badge">⚡ Powered by {get_provider_info()["name"]} + LangChain</div>'
        '<h2 class="welcome-title">Hola, soy tu <span class="gradient-text">asistente de retail</span></h2>'
        '<p class="welcome-subtitle">'
        'Encuentra productos, rastrea pedidos y gestiona garantías. '
        'Estoy aquí para hacer tu experiencia más fácil.'
        '</p>'
        '</div>',
        unsafe_allow_html=True
    )

    # Feature cards
    st.markdown(
        '<div class="feature-grid animate-in animate-in-delay-1">'
        '<div class="feature-card">'
        '<span class="feature-icon">🛍️</span>'
        '<div class="feature-title">Ventas</div>'
        '<div class="feature-desc">Productos que se ajusten a tus necesidades</div>'
        '</div>'
        '<div class="feature-card">'
        '<span class="feature-icon">📦</span>'
        '<div class="feature-title">Pedidos</div>'
        '<div class="feature-desc">Rastrea tus compras en tiempo real</div>'
        '</div>'
        '<div class="feature-card">'
        '<span class="feature-icon">🔧</span>'
        '<div class="feature-title">Garantías</div>'
        '<div class="feature-desc">Soporte técnico y garantías</div>'
        '</div>'
        '<div class="feature-card">'
        '<span class="feature-icon">👤</span>'
        '<div class="feature-title">Cuenta</div>'
        '<div class="feature-desc">Gestiona tu perfil de cliente</div>'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    # Clickable example prompts
    st.markdown(
        '<div class="examples-section animate-in animate-in-delay-2">'
        '<div class="examples-title">Prueba preguntando</div>'
        '</div>',
        unsafe_allow_html=True
    )

    examples = [
        "Un portátil para diseño por menos de 5 millones",
        "¿Dónde está mi pedido ORD-2024-001?",
        "Mi TV tiene problemas, ¿cubre la garantía?",
        "Comparar celulares gama media"
    ]

    cols = st.columns(2)
    for i, example in enumerate(examples):
        col = cols[i % 2]
        with col:
            if st.button(example, key=f"example_{i}", use_container_width=True):
                st.session_state.pending_prompt = example
                st.rerun()
