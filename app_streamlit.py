import streamlit as st
import requests
import json

# ============================================
# CONFIGURACIÓN DE LA PÁGINA
# ============================================
st.set_page_config(
    page_title="Predicción APU MetroPT3",
    page_icon="🚇",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# CSS PERSONALIZADO - Tema Oscuro Unificado
# ============================================
st.markdown("""
<style>
    /* Fondo general oscuro */
    .main {
        background-color: #1a1a1a;
        color: #ffffff;
    }
    
    /* Ocultar elementos de Streamlit */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* HEADER PRINCIPAL */
    .header-container {
        background: #2d2d2d;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #444;
        margin-bottom: 20px;
        text-align: center;
    }
    
    .header-title {
        font-size: 24px;
        font-weight: bold;
        color: #ffffff;
        margin-bottom: 8px;
    }
    
    .header-subtitle {
        font-size: 14px;
        color: #999999;
    }

    /* TÍTULOS DE SECCIÓN */
    .section-title {
        font-size: 20px;
        font-weight: bold;
        color: #ffffff;
        margin: 20px 0 16px 0;
        padding-left: 8px;
        border-left: 4px solid #6366f1;
    }

    /* CARDS de sensores */
    .sensor-card {
        background: #2d2d2d;
        padding: 16px 20px;
        border-radius: 8px;
        border: 1px solid #444;
        margin-bottom: 12px;
        color: #ffffff;
    }

    /* BOTÓN PRINCIPAL */
    .stButton>button {
        width: 100%;
        background-color: #6366f1;
        color: white;
        padding: 18px;
        font-size: 20px;
        font-weight: 600;
        border-radius: 8px;
        border: none;
        transition: 0.2s ease;
        margin-top: 20px;
    }

    .stButton>button:hover {
        background-color: #4f46e5;
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
    }

    /* RESULTADO: Normal */
    .resultado-normal {
        background-color: #10b981;
        color: white;
        padding: 20px;
        border-radius: 8px;
        text-align: center;
        font-size: 24px;
        font-weight: bold;
        margin: 20px 0;
    }

    /* RESULTADO: Riesgo */
    .resultado-riesgo {
        background-color: #ef4444;
        color: white;
        padding: 20px;
        border-radius: 8px;
        text-align: center;
        font-size: 24px;
        font-weight: bold;
        margin: 20px 0;
    }

    .resultado-mensaje {
        text-align: center;
        color: #ffffff;
        font-size: 16px;
        margin-bottom: 20px;
    }

    /* Título de detalles */
    .details-title {
        font-size: 18px;
        font-weight: bold;
        color: #ffffff;
        margin: 20px 0 12px 0;
    }

    /* Tarjetas Métricas */
    .metric-card {
        background: #2d2d2d;
        padding: 16px 20px;
        border-radius: 8px;
        border: 1px solid #444;
        text-align: center;
    }
    
    .metric-label {
        font-size: 12px;
        color: #ffffff;
        margin-bottom: 6px;
    }
    
    .metric-value {
        font-size: 20px;
        font-weight: bold;
        color: #ffffff;
    }

    /* Info Box */
    .info-box {
        background: #2d2d2d;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #444;
        margin-top: 20px;
    }
    
    .info-title {
        font-size: 16px;
        font-weight: bold;
        color: #ffffff;
        margin-bottom: 12px;
    }
    
    .info-text {
        color: #999999;
        font-size: 14px;
        margin-bottom: 4px;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #1a1a1a;
    }
    
    section[data-testid="stSidebar"] > div {
        background-color: #1a1a1a;
    }

    /* Inputs y Sliders */
    .stTextInput > div > div > input {
        background-color: #2d2d2d;
        color: #ffffff;
        border: 1px solid #444;
    }
    
    .stSlider > div > div > div {
        background-color: #2d2d2d;
    }
    
    .stCheckbox > label {
        color: #ffffff;
    }

    /* Divider */
    hr {
        border-color: #444;
    }
</style>
""", unsafe_allow_html=True)

# ============================================
# HEADER PRINCIPAL
# ============================================
st.markdown("""
<div class="header-container">
    <div class="header-title">🚇 Sistema de Predicción APU - MetroPT3</div>
    <div class="header-subtitle">Sistema de monitoreo y predicción de fallas</div>
</div>
""", unsafe_allow_html=True)

# ============================================
# SESSION STATE API URL
# ============================================
if "api_url" not in st.session_state:
    st.session_state.api_url = "http://localhost:5001"

# ============================================
# SIDEBAR
# ============================================
with st.sidebar:
    st.markdown('<p style="font-size: 18px; font-weight: bold; color: #fff;">⚙️ Configuración del Backend</p>', unsafe_allow_html=True)

    api_url_input = st.text_input(
        "URL del Backend",
        value=st.session_state.api_url,
        help="Ejemplo: http://localhost:5001"
    )

    if api_url_input != st.session_state.api_url:
        st.session_state.api_url = api_url_input

    st.divider()

    # Botón probar conexión
    if st.button("🔌 Probar Conexión", use_container_width=True):
        try:
            with st.spinner("Conectando..."):
                response = requests.get(f"{st.session_state.api_url}/health", timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    if data.get("modelo_cargado") and data.get("scaler_cargado"):
                        st.success("✅ Conexión exitosa - Modelo cargado")
                    else:
                        st.warning("⚠️ Conectado pero modelo no disponible")
                else:
                    st.error(f"❌ Error {response.status_code}")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")

    st.divider()

    st.markdown("""
    <div class="info-box">
        <div class="info-title">ℹ️ Información del Sistema</div>
        <div class="info-text">Dataset: MetroPT3</div>
        <div class="info-text">Modelo: KNN</div>
        <div class="info-text">Sensores: 12 características</div>
    </div>
    """, unsafe_allow_html=True)

# ============================================
# LAYOUT 2 COLUMNAS
# ============================================
api_url = st.session_state.api_url
col1, col2 = st.columns(2)

# ============================================
# COLUMNA IZQUIERDA – Sensores analógicos
# ============================================
with col1:
    st.markdown('<div class="section-title">📊 Sensores Analógicos</div>', unsafe_allow_html=True)

    def card_start(): st.markdown('<div class="sensor-card">', unsafe_allow_html=True)
    def card_end(): st.markdown('</div>', unsafe_allow_html=True)

    card_start()
    TP2 = st.slider("🔵 TP2 - Presión TP2", -0.05, 10.0, 9.358, 0.001)
    card_end()

    card_start()
    TP3 = st.slider("🔵 TP3 - Presión TP3", -0.05, 10.0, 9.340, 0.001)
    card_end()

    card_start()
    H1 = st.slider("🔵 H1 - Presión H1", -0.05, 1.0, -0.024, 0.001)
    card_end()

    card_start()
    DV_pressure = st.slider("🔵 DV Pressure", -0.05, 10.0, 9.358, 0.001)
    card_end()

    card_start()
    Reservoirs = st.slider("💧 Reservoirs", 0.0, 100.0, 53.60, 0.01)
    card_end()

    card_start()
    Motor_current = st.slider("⚡ Motor Current", 0.0, 1.0, 0.0, 0.001)
    card_end()

    card_start()
    Oil_temperature = st.slider("🌡️ Oil Temperature", 0.0, 1.0, 0.040, 0.001)
    card_end()

# ============================================
# COLUMNA DERECHA – Señales digitales
# ============================================
with col2:
    st.markdown('<div class="section-title">🔌 Señales Digitales</div>', unsafe_allow_html=True)

    card_start()
    COMP = 1.0 if st.checkbox("🔧 COMP", value=True) else 0.0
    card_end()

    card_start()
    DV_eletric = 1.0 if st.checkbox("⚡ DV Electric", value=True) else 0.0
    card_end()

    card_start()
    Towers = 1.0 if st.checkbox("🗼 Towers", value=False) else 0.0
    card_end()

    card_start()
    MPG = 1.0 if st.checkbox("🔵 MPG", value=True) else 0.0
    card_end()

    card_start()
    LPS = 1.0 if st.checkbox("🔴 LPS", value=False) else 0.0
    card_end()

# ============================================
# BOTÓN DE PREDICCIÓN
# ============================================
if st.button("🔍 REALIZAR PREDICCIÓN"):
    sensor_data = {
        "TP2": float(TP2),
        "TP3": float(TP3),
        "H1": float(H1),
        "DV_pressure": float(DV_pressure),
        "Reservoirs": float(Reservoirs),
        "Motor_current": float(Motor_current),
        "Oil_temperature": float(Oil_temperature),
        "COMP": float(COMP),
        "DV_eletric": float(DV_eletric),
        "Towers": float(Towers),
        "MPG": float(MPG),
        "LPS": float(LPS)
    }

    try:
        with st.spinner("🔄 Analizando datos..."):
            response = requests.post(
                f"{api_url}/predict",
                json=sensor_data,
                timeout=10
            )

            if response.status_code == 200:
                result = response.json()

                prob = result["probabilidad_riesgo"]
                pred = result["prediccion"]
                msg = result["mensaje"]
                confianza = result.get("confianza", max(prob, 1-prob))

                # Resultado principal
                if pred == 0:
                    st.markdown('<div class="resultado-normal">✅ SISTEMA NORMAL</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="resultado-riesgo">⚠️ RIESGO DETECTADO</div>', unsafe_allow_html=True)

                st.markdown(f'<div class="resultado-mensaje">{msg}</div>', unsafe_allow_html=True)

                # Detalles de predicción
                st.markdown('<div class="details-title">📈 Detalles de Predicción</div>', unsafe_allow_html=True)
                
                a, b, c = st.columns(3)

                with a:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-label">Prob. Riesgo</div>
                        <div class="metric-value" style="color: #ef4444;">{prob*100:.1f}%</div>
                    </div>
                    """, unsafe_allow_html=True)

                with b:
                    estado = "RIESGO" if pred == 1 else "NORMAL"
                    color = "#ef4444" if pred == 1 else "#10b981"
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-label">Estado</div>
                        <div class="metric-value" style="color: {color};">{estado}</div>
                    </div>
                    """, unsafe_allow_html=True)

                with c:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-label">Confianza</div>
                        <div class="metric-value">{confianza*100:.1f}%</div>
                    </div>
                    """, unsafe_allow_html=True)

                with st.expander("📋 Ver valores enviados"):
                    st.json(sensor_data)

            else:
                st.error(f"❌ Error {response.status_code}: {response.text}")

    except Exception as e:
        st.error(f"❌ Error: {str(e)}")