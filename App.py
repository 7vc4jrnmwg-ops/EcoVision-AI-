import streamlit as st
from ultralytics import YOLO
from PIL import Image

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

st.markdown(
    """
    <style>
    /* Делаем весь сайт нежно-зеленым */
    .stApp {
        background-color: #E8F5E9 !important; 
    }

    /* Левая анимация */
    .stApp::before {
        content: "";
        position: fixed;
        left: 0;
        top: 50%;
        transform: translateY(-50%);
        width: 250px; /* Размер анимации */
        height: 250px;
        background-image: url("https://media.giphy.com/media/3o7TKuEsB7bJ0hG1XW/giphy.gif");
        background-size: contain;
        background-repeat: no-repeat;
        z-index: 0; /* Прячем за текст */
    }

    /* Правая анимация */
    .stApp::after {
        content: "";
        position: fixed;
        right: 0;
        top: 50%;
        transform: translateY(-50%);
        width: 250px;
        height: 250px;
        background-image: url("https://media.giphy.com/media/3o7TKuEsB7bJ0hG1XW/giphy.gif");
        background-size: contain;
        background-repeat: no-repeat;
        z-index: 0;
    }

    /* Белая подложка по центру, чтобы текст легко читался на фоне анимации */
    .block-container {
        background-color: rgba(255, 255, 255, 0.9);
        border-radius: 15px;
        padding: 2rem;
        z-index: 1;
        position: relative;
    }
    </style>
    """,
    unsafe_allow_html=True
)
