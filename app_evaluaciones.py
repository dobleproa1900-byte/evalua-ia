import streamlit as st
from groq import Groq
import datetime

st.set_page_config(
    page_title="EvaluaIA — Generador de Evaluaciones Primaria",
    page_icon="📝",
    layout="wide"
)

# Login
if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

DEMO_USER = "docente"
DEMO_PASS = "evalua2026"

if not st.session_state.autenticado:
    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown("<h1 style='text-align:center'>📝 EvaluaIA</h1>", unsafe_allow_html=True)
        st.markdown("<h4 style='text-align:center;color:gray'>Generador de Evaluaciones para Nivel Primario</h4>", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        with st.form("login_form"):
            usuario = st.text_input("Usuario:", placeholder="docente")
            clave = st.text_input("Contraseña:", type="password", placeholder="••••••••")
            st.caption("ℹ️ Demo: usuario `docente` / contraseña `evalua2026`")
            if st.form_submit_button("Ingresar", type="primary"):
                if usuario == DEMO_USER and clave == DEMO_PASS:
                    st.session_state.autenticado = True
                    st.rerun()
                else:
                    st.error("❌ Usuario o contraseña incorrectos.")
    st.stop()

# Groq
try:
    client = Groq(api_key=st.secrets["GROQ_API_KEY"])
except Exception:
    client = None

# Header
col_titulo, col_logout = st.columns([5, 1])
with col_titulo:
    st.title("📝 EvaluaIA — Generador de Evaluaciones Primaria")
    st.markdown("*Evaluaciones adaptadas al Diseño Curricular de la Provincia de Buenos Aires*")
with col_logout:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🚪 Cerrar sesión"):
        st.session_state.autenticado = False
        st.rerun()

st.markdown("---")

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
                    
                    prompt_sistema = (
                        "Sos una docente experta de nivel primario de la Provincia de Buenos Aires. "
                        "Tu tarea es crear evaluaciones escolares de alta calidad, adaptadas al nivel cognitivo del grado indicado, "
                        "alineadas al Diseño Curricular bonaerense. "
                        "Las evaluaciones deben tener lenguaje claro, simple y apropiado para la edad del alumno. "
                        "Incluí siempre un encabezado con: Nombre del alumno, Fecha, Grado. "
                        "Numerá cada ejercicio claramente. "
                        "Al final incluí una tabla de calificación con puntaje por ejercicio."
                    )

                    prompt_usuario = (
                        f"Creá una evaluación de {area_sel} para {grado_sel} (alumnos de {edad} años). "
                        f"Tipo de ejercicios: {tipo_sel}. "
                        f"Cantidad de ejercicios: {cant_ejercicios}. "
                        f"{tema_extra} "
                        f"Docente: {nombre_docente if nombre_docente else 'Sin especificar'}. "
                        f"Escuela: {nombre_escuela if nombre_escuela else 'Sin especificar'}. "
                        f"Fecha: {datetime.date.today().strftime('%d/%m/%Y')}. "
                        "Usá lenguaje apropiado para la edad. Los ejercicios deben ser claros y con espacio para que el alumno escriba. "
                        "Al final incluí una grilla de corrección para el docente."
                    )

                    completion = client.chat.completions.create(
                        messages=[
                            {"role": "system", "content": prompt_sistema},
                            {"role": "user", "content": prompt_usuario}
                        ],
                        model="llama-3.3-70b-versatile",
                        temperature=0.4,
                    )

                    evaluacion = completion.choices[0].message.content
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
