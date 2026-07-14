import streamlit as st
import anthropic
import datetime

st.set_page_config(
    page_title="EvaluaIA — Generador de Evaluaciones Primaria",
    page_icon="📝",
    layout="wide"
)

# ==========================================
# ESTILOS PERSONALIZADOS
# ==========================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --primary: #7c3aed;
    --primary-dark: #5b21b6;
    --accent: #f59e0b;
    --success: #10b981;
    --warning: #f59e0b;
    --danger: #ef4444;
    --card-bg: #ffffff;
    --text-main: #1e293b;
    --text-muted: #64748b;
    --border: #e2e8f0;
}

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.stApp { background: linear-gradient(180deg, #faf5ff 0%, #eef2ff 100%); }

.app-header {
    background: linear-gradient(120deg, var(--primary) 0%, var(--primary-dark) 100%);
    padding: 1.75rem 2rem;
    border-radius: 16px;
    margin-bottom: 1rem;
    box-shadow: 0 10px 30px -12px rgba(124, 58, 237, 0.45);
}
.app-header h1 { color: #ffffff !important; font-weight: 800; font-size: 1.9rem; margin: 0; }
.app-header p { color: rgba(255,255,255,0.88) !important; font-size: 1rem; margin: 0.25rem 0 0 0; }

[data-testid="stForm"], [data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--card-bg);
    padding: 1.5rem 1.75rem;
    border-radius: 18px;
    border: 1px solid var(--border);
    box-shadow: 0 15px 35px -20px rgba(15, 23, 42, 0.25);
}

.stTabs [data-baseweb="tab-list"] { gap: 4px; background: #ffffff; padding: 6px; border-radius: 12px; border: 1px solid var(--border); }
.stTabs [data-baseweb="tab"] { border-radius: 8px; padding: 10px 18px; font-weight: 600; color: var(--text-muted); }
.stTabs [aria-selected="true"] { background: var(--primary) !important; color: #ffffff !important; }

.stButton > button, .stDownloadButton > button {
    border-radius: 10px;
    font-weight: 600;
    border: 1px solid var(--border);
    transition: all 0.15s ease;
}
.stButton > button[kind^="primary"], .stFormSubmitButton > button[kind^="primary"], .stDownloadButton > button[kind^="primary"] {
    background: linear-gradient(120deg, var(--primary), var(--primary-dark)) !important;
    border: none !important;
    color: #ffffff !important;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 8px 18px -8px rgba(124,58,237,0.5);
}

[data-testid="stAlert"] { border-radius: 12px; }

h2, h3 { color: var(--text-main); font-weight: 700; }
hr { border-color: var(--border) !important; }
</style>
""", unsafe_allow_html=True)

# Login
if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

DEMO_USER = "docente"
DEMO_PASS = "evalua2026"

if not st.session_state.autenticado:
    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(
            """
            <div style='text-align:center; margin-bottom: 1.5rem;'>
                <div style='font-size:3rem; line-height:1;'>📝</div>
                <h1 style='color:#5b21b6; font-weight:800; margin:0.3rem 0 0 0;'>EvaluaIA</h1>
                <p style='color:#64748b; font-size:1rem; margin-top:0.3rem;'>Generador de Evaluaciones para Nivel Primario</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        with st.form("login_form"):
            usuario = st.text_input("Usuario:", placeholder="docente")
            clave = st.text_input("Contraseña:", type="password", placeholder="••••••••")
            st.caption("ℹ️ Demo: usuario `docente` / contraseña `evalua2026`")
            if st.form_submit_button("Ingresar", type="primary", use_container_width=True):
                if usuario == DEMO_USER and clave == DEMO_PASS:
                    st.session_state.autenticado = True
                    st.rerun()
                else:
                    st.error("❌ Usuario o contraseña incorrectos.")
    st.stop()

# Anthropic
try:
    client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])
except Exception:
    client = None

# Header
col_titulo, col_logout = st.columns([5, 1])
with col_titulo:
    st.markdown(
        """
        <div class="app-header">
            <h1>📝 EvaluaIA — Generador de Evaluaciones Primaria</h1>
            <p>Evaluaciones adaptadas al Diseño Curricular de la Provincia de Buenos Aires</p>
        </div>
        """,
        unsafe_allow_html=True
    )
with col_logout:
    st.markdown("<br><br>", unsafe_allow_html=True)
    if st.button("🚪 Cerrar sesión", use_container_width=True):
        st.session_state.autenticado = False
        st.rerun()

# Mapeo de grados y edades
GRADOS = {
    "1° Grado (6 años)": 1,
    "2° Grado (7 años)": 2,
    "3° Grado (8 años)": 3,
    "4° Grado (9 años)": 4,
    "5° Grado (10 años)": 5,
    "6° Grado (11 años)": 6,
}

AREAS = [
    "Prácticas del Lenguaje",
    "Matemática",
    "Ciencias Sociales",
    "Ciencias Naturales",
]

TIPOS = [
    "Opción múltiple",
    "Completar espacios en blanco",
    "Verdadero o Falso",
    "Preguntas abiertas",
    "Mixta (todos los tipos)",
]

col_izq, col_der = st.columns([1, 1.5])

with col_izq:
    with st.container(border=True):
        st.subheader("⚙️ Configuración de la Evaluación")

        grado_sel = st.selectbox("Grado:", list(GRADOS.keys()))
        area_sel = st.selectbox("Área Curricular:", AREAS)
        tipo_sel = st.selectbox("Tipo de ejercicios:", TIPOS)
        tema_sel = st.text_input("Tema específico (opcional):", placeholder="Ej: Los animales vertebrados, La suma y resta, etc.")
        cant_ejercicios = st.slider("Cantidad de ejercicios:", min_value=3, max_value=10, value=5)
        nombre_docente = st.text_input("Nombre del/la docente:", placeholder="Ej: Maestra Laura García")
        nombre_escuela = st.text_input("Nombre de la escuela:", placeholder="Ej: Escuela N°5 San Pedro")

        generar = st.button("✨ Generar Evaluación", type="primary", use_container_width=True)

with col_der:
    st.subheader("📄 Evaluación Generada")

    if generar:
        if client is None:
            st.error("❌ Cliente de IA no inicializado. Verificá las claves.")
        else:
            numero_grado = GRADOS[grado_sel]
            edad = numero_grado + 5

            with st.spinner(f"Generando evaluación de {area_sel} para {grado_sel}..."):
                try:
                    tema_extra = f"El tema específico es: {tema_sel}." if tema_sel else ""
                    
                    if numero_grado <= 2:
                        guia_dificultad = (
                            "NIVEL: Primer ciclo inicial (6-7 años, recién alfabetizándose). "
                            "Reglas estrictas: oraciones de máximo 6 palabras, una sola idea por consigna, "
                            "vocabulario muy básico y concreto (objetos, animales, colores, familia), "
                            "números solo del 1 al 10 en matemática, "
                            "preferir marcar con una X, unir con flechas o encerrar el dibujo correcto antes que escribir, "
                            "en Sociales y Naturales usar ejemplos muy simples de la casa y el barrio, "
                            "una sola acción por consigna (ej: 'Marcá la X', no 'Marcá la X y escribí por qué'), "
                            "cada consigna debe poder resolverse en segundos, sin razonamiento complejo."
                        )
                    elif numero_grado <= 4:
                        guia_dificultad = (
                            "NIVEL: Segundo ciclo inicial (8-9 años). "
                            "Oraciones de máximo 10 palabras, consignas con un solo paso claro, "
                            "vocabulario escolar simple y cotidiano, números hasta el 100 en matemática, "
                            "respuestas cortas: completar una palabra, marcar opción, unir, "
                            "ejemplos muy cercanos a la experiencia diaria del alumno."
                        )
                    else:
                        guia_dificultad = (
                            "NIVEL: Segundo ciclo avanzado (10-11 años). "
                            "Oraciones de máximo 14 palabras, consignas con uno o dos pasos simples, "
                            "vocabulario claro sin tecnicismos sin explicar, "
                            "problemas de matemática con una sola operación principal por ejercicio, "
                            "si se pide justificar, que sea con una oración corta."
                        )

                    prompt_sistema = (
                        "Sos una docente experta de nivel primario de la Provincia de Buenos Aires, especializada en "
                        "adaptar el lenguaje y la complejidad de las consignas a la edad exacta del alumno. "
                        "Tu prioridad número uno es que un chico de esa edad pueda LEER y ENTENDER la consigna sin ayuda del adulto. "
                        "Si la pregunta no se entendería para un chico de esa edad, está mal hecha. "
                        "Alineate al Diseño Curricular bonaerense pero sin usar jerga técnica en las consignas. "
                        "Incluí siempre un encabezado con: Nombre del alumno, Fecha, Grado. "
                        "Numerá cada ejercicio claramente y dejá renglones o espacio en blanco para responder. "
                        "Al final incluí una tabla de calificación simple con puntaje por ejercicio."
                    )

                    prompt_usuario = (
                        f"Creá una evaluación de {area_sel} para {grado_sel} (alumnos de {edad} años exactos).\n\n"
                        f"{guia_dificultad}\n\n"
                        f"Tipo de ejercicios: {tipo_sel}. "
                        f"Cantidad de ejercicios: {cant_ejercicios}. "
                        f"{tema_extra}\n"
                        f"Docente: {nombre_docente if nombre_docente else 'Sin especificar'}. "
                        f"Escuela: {nombre_escuela if nombre_escuela else 'Sin especificar'}. "
                        f"Fecha: {datetime.date.today().strftime('%d/%m/%Y')}.\n\n"
                        "Antes de escribir cada consigna, pensá: '¿un chico de esta edad, leyendo solo, entendería "
                        "qué tiene que hacer?'. Si la respuesta es no, simplificá. "
                        "Al final incluí una grilla de corrección para el docente."
                    )

                    respuesta = client.messages.create(
                        model="claude-sonnet-4-6",
                        max_tokens=8192,
                        temperature=0.4,
                        system=prompt_sistema,
                        messages=[
                            {"role": "user", "content": prompt_usuario}
                        ],
                    )

                    evaluacion = next(b.text for b in respuesta.content if b.type == "text")
                    st.session_state["evaluacion_generada"] = evaluacion
                    st.session_state["config_eval"] = {
                        "grado": grado_sel,
                        "area": area_sel,
                        "fecha": datetime.date.today().strftime('%d/%m/%Y')
                    }

                except Exception as e:
                    st.error(f"Error al generar: {str(e)}")

    if "evaluacion_generada" in st.session_state:
        evaluacion = st.session_state["evaluacion_generada"]
        config = st.session_state["config_eval"]

        st.success("✅ ¡Evaluación generada con éxito!")
        st.markdown("---")
        st.markdown(evaluacion)
        st.markdown("---")

        # Botón de descarga para imprimir
        nombre_archivo = f"Evaluacion_{config['area'].replace(' ', '_')}_{config['grado'].replace(' ', '_')}_{config['fecha'].replace('/', '-')}.txt"
        st.download_button(
            label="🖨️ Descargar para imprimir (.txt)",
            data=evaluacion.encode("utf-8"),
            file_name=nombre_archivo,
            mime="text/plain",
            use_container_width=True
        )

        # Versión HTML para imprimir
        html_evaluacion = f"""
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<style>
  body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; font-size: 14px; line-height: 1.8; }}
  h1 {{ text-align: center; font-size: 18px; margin-bottom: 5px; }}
  h2 {{ font-size: 15px; }}
  .encabezado {{ border: 1px solid #000; padding: 10px; margin-bottom: 20px; }}
  @media print {{ button {{ display: none; }} }}
</style>
</head>
<body>
<div class="encabezado">
  <h1>EVALUACIÓN — {config['area'].upper()}</h1>
  <h2>{config['grado']} · Fecha: {config['fecha']}</h2>
</div>
<pre style="white-space: pre-wrap; font-family: Arial; font-size: 14px;">{evaluacion}</pre>
<script>window.onload = function() {{ window.print(); }}</script>
</body>
</html>
"""
        st.download_button(
            label="🖨️ Descargar versión imprimible (HTML)",
            data=html_evaluacion.encode("utf-8"),
            file_name=nombre_archivo.replace(".txt", ".html"),
            mime="text/html",
            use_container_width=True
        )
    else:
        st.info("👈 Configurá los parámetros y hacé clic en **Generar Evaluación**.")
