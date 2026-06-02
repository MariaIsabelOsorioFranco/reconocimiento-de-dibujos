import os
import streamlit as st
import base64
from openai import OpenAI
import numpy as np
from PIL import Image
from streamlit_drawable_canvas import st_canvas

# Función para codificar la imagen
def encode_image_to_base64(image_path):
    try:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")
    except FileNotFoundError:
        return "Error: Imagen no encontrada."

# Configuración de página
st.set_page_config(page_title='NeuroPanel Verde', page_icon="🌿", layout="wide")

# Estilos Verde Clarito
st.markdown("""
<style>
    /* Fondo verde menta suave */
    .stApp {
        background: linear-gradient(135deg, #e8f5e9, #c8e6c9);
    }
    
    /* Sidebar verde */
    section[data-testid="stSidebar"] {
        background-color: #a5d6a7 !important;
    }
    
    h1, h2, h3 {
        color: #2e7d32 !important;
        font-family: 'Segoe UI', sans-serif;
    }
    
    .stButton>button {
        background-color: #4caf50 !important;
        color: white !important;
        border-radius: 12px;
        border: none;
    }
    
    .stTextInput>div>div>input {
        border: 2px solid #81c784 !important;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Título y presentación
st.title('🌿 NeuroPanel AI')
with st.sidebar:
    st.subheader("Acerca de:")
    st.write("Explorando la capacidad de la IA para interpretar bocetos artísticos en tiempo real.")

st.subheader("Dibuja tu boceto en el panel y presiona el botón para analizarlo")

# Configuración del Canvas
stroke_width = st.sidebar.slider('Ancho de línea', 1, 30, 5)
canvas_result = st_canvas(
    fill_color="rgba(255, 255, 255, 1)",
    stroke_width=stroke_width,
    stroke_color="#000000",
    background_color="#FFFFFF",
    height=300,
    width=400,
    drawing_mode="freedraw",
    key="canvas",
)

# API Key
ke = st.text_input('🔑 Ingresa tu Clave de OpenAI', type="password")
analyze_button = st.button("✨ Analiza el boceto", type="primary")

# Procesamiento
if canvas_result.image_data is not None and ke and analyze_button:
    client = OpenAI(api_key=ke)
    
    with st.spinner("Analizando tu creación..."):
        # Guardar y codificar
        input_numpy_array = canvas_result.image_data.astype('uint8')
        input_image = Image.fromarray(input_numpy_array, 'RGBA')
        input_image.save('boceto.png')
        base64_image = encode_image_to_base64("boceto.png")
        
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Describe brevemente en español qué aparece en este dibujo."},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_image}"}}
                    ]
                }]
            )
            
            respuesta = response.choices[0].message.content
            st.markdown("### 🌿 Resultado del Análisis:")
            st.success(respuesta)
            
        except Exception as e:
            st.error(f"Ocurrió un error: {e}")

elif analyze_button and not ke:
    st.warning("⚠️ Por favor, ingresa tu clave API para continuar.")
