import streamlit as st
from ultralytics import YOLO
from PIL import Image
st.markdown(
    st.markdown(
    """
    <style>
    /* Твой фон */
    .stApp {
        background-image: url("https://img.freepik.com/free-vector/flat-world-environment-day-background_23-2148904580.jpg"); 
        /* Внимание: если ты загрузила свою картинку, вставь ее ссылку сюда вместо этой */
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }

    /* Плотная белая подложка (100% непрозрачная) */
    .block-container {
        background-color: #FFFFFF !important; 
        border-radius: 15px;
        padding: 2rem;
        margin-top: 2rem;
        margin-bottom: 2rem;
        box-shadow: 0px 4px 10px rgba(0,0,0,0.2); /* Тень для красоты */
    }

    /* Жестко делаем весь текст черным, чтобы его было видно */
    h1, h2, h3, h4, p, label, .stMarkdown {
        color: #1E1E1E !important; 
    }
    </style>
    """,
    unsafe_allow_html=True
)
    """
    <style>
    .stApp {
        background-image: url("https://img.freepik.com/free-vector/flat-world-environment-day-background_23-2148904580.jpg");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }
    .block-container {
        background-color: rgba(255, 255, 255, 0.85);
        border-radius: 15px;
        padding: 2rem;
        margin-top: 2rem;
        margin-bottom: 2rem;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Модельді жүктеу
@st.cache_resource
def load_model():
    return YOLO('yolov8n.pt')

model = load_model()

st.title("EcoVision AI - Қоқысты сұрыптау")
st.write("Қоқыстың суретін жүктеңіз, ЖИ оның түрін анықтайды.")

uploaded_file = st.file_uploader("Суретті таңдаңыз...", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    image = Image.open(uploaded_file)
    st.image(image, caption='Жүктелген сурет', use_column_width=True)
    
    with st.spinner('ЖИ суретті талдап жатыр...'):
        results = model(image)
        
        # Нәтижені алу
        names = model.names
        detected_objects = []
        for r in results:
            for c in r.boxes.cls:
                detected_objects.append(names[int(c)])
        
        if detected_objects:
            st.success(f"Анықталған нысандар: {', '.join(set(detected_objects))}")
            
            # Қай контейнерге тастау керектігін анықтау (қарапайым логика)
            for obj in set(detected_objects):
                if obj in ['bottle', 'cup', 'wine glass']:
                    st.info(f"**{obj}** -> Пластик немесе Шыны контейнеріне тастаңыз.")
                elif obj in ['book', 'paper']:
                    st.info(f"**{obj}** -> Қағаз контейнеріне тастаңыз.")
                elif obj in ['banana', 'apple', 'orange', 'carrot']:
                    st.info(f"**{obj}** -> Органикалық қалдықтар контейнеріне тастаңыз.")
                else:
                    st.warning(f"**{obj}** -> Бұл нысанның нақты қай контейнерге жататынын тексеріңіз.")
        else:
            st.warning("Ештеңе анықталмады. Басқа сурет жүктеп көріңіз.")

