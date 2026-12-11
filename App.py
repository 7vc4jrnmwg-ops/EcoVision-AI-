import streamlit as st
from ultralytics import YOLO
from PIL import Image

# Стили (Фон и текст)
st.markdown(
    """
    <style>
    .stApp {
        background-image: url("https://img.freepik.com/free-vector/flat-world-environment-day-background_23-2148904580.jpg");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }
    .block-container {
        background-color: #FFFFFF !important;
        border-radius: 15px;
        padding: 2rem;
        margin-top: 2rem;
        margin-bottom: 2rem;
        box-shadow: 0px 4px 10px rgba(0,0,0,0.2);
    }
    h1, h2, h3, h4, p, label, .stMarkdown {
        color: #1E1E1E !important;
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

import streamlit as st
from ultralytics import YOLO
from PIL import Image
import pandas as pd
from datetime import datetime

# -----------------------------
# БЕТ БАПТАУЛАРЫ
# -----------------------------

st.set_page_config(
    page_title="EcoVision AI",
    page_icon="🌱",
    layout="wide"
)

# -----------------------------
# ДИЗАЙН
# -----------------------------

st.markdown("""
<style>

.stApp {
    background-image: url(
    "https://img.freepik.com/free-vector/flat-world-environment-day-background_23-2148904580.jpg"
    );
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}

.block-container {
    background-color: rgba(255,255,255,0.96);
    border-radius: 20px;
    padding: 2rem;
    margin-top: 2rem;
    box-shadow: 0px 4px 15px rgba(0,0,0,0.15);
}

h1, h2, h3, p, label {
    color: #1E1E1E !important;
}

div.stButton > button {
    background-color: #238B57;
    color: white;
    border-radius: 10px;
    border: none;
    padding: 10px 20px;
}

div.stButton > button:hover {
    background-color: #176B40;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# -----------------------------
# AI МОДЕЛІ
# -----------------------------

@st.cache_resource
def load_model():
    return YOLO("yolov8n.pt")

model = load_model()


# -----------------------------
# СЕССИЯЛЫҚ ДЕРЕКТЕР
# -----------------------------

if "history" not in st.session_state:
    st.session_state.history = []


# -----------------------------
# ҚОҚЫСТЫ СҰРЫПТАУ
# -----------------------------

def classify_waste(obj):

    obj = obj.lower()

    plastic = ["bottle"]
    paper = ["book"]
    organic = ["banana", "apple", "orange", "carrot"]
    glass = ["wine glass"]

    if obj in plastic:
        return (
            "Пластик",
            "🟡",
            "Бөтелкені босатып, пластик қалдықтарын "
            "қабылдайтын контейнерге салыңыз."
        )

    elif obj in paper:
        return (
            "Қағаз",
            "🔵",
            "Қағазды құрғақ күйде жинап, қайта өңдеуге жіберіңіз."
        )

    elif obj in organic:
        return (
            "Органикалық қалдық",
            "🟢",
            "Органикалық қалдықтарды бөлек жинаңыз."
        )

    elif obj in glass:
        return (
            "Шыны",
            "🟢",
            "Шыны қалдықтарын арнайы шыны контейнеріне салыңыз."
        )

    else:
        return (
            "Анықталмаған қалдық",
            "⚪",
            "Бұл заттың материалын тексеріп, жергілікті "
            "сұрыптау ережесін қараңыз."
        )


# -----------------------------
# БАС ТАҚЫРЫП
# -----------------------------

st.title("🌱 EcoVision AI")

st.subheader("Ақылды экологиялық сұрыптау платформасы")

st.write(
    "Жасанды интеллект көмегімен қалдықтарды анықтап, "
    "оларды дұрыс сұрыптауға көмектесеміз."
)

st.divider()


# -----------------------------
# МӘЗІР
# -----------------------------

menu = st.sidebar.radio(
    "📌 Басты мәзір",
    [
        "🏠 Басты бет",
        "♻️ Қоқысты анықтау",
        "📊 Экологиялық статистика",
        "💡 Экологиялық кеңестер",
        "ℹ️ Жоба туралы"
    ]
)


# -----------------------------
# 1. БАСТЫ БЕТ
# -----------------------------

if menu == "🏠 Басты бет":

    st.header("Қош келдіңіз! 🌍")

    st.write("""
    EcoVision AI — қоршаған ортаны қорғауға және
    қалдықтарды дұрыс сұрыптауға арналған
    жасанды интеллект платформасы.
    """)

    col1, col2, col3 = st.columns(3)

    col1.metric("🤖 AI технологиясы", "YOLO")
    col2.metric("♻️ Бағыты", "Экология")
    col3.metric("🌱 Мақсаты", "Таза орта")

    st.info(
        "Қоқысты анықтау бөлімінде сурет жүктеп, "
        "жасанды интеллект арқылы оның түрін анықтаңыз."
    )


# -----------------------------
# 2. ҚОҚЫСТЫ АНЫҚТАУ
# -----------------------------

elif menu == "♻️ Қоқысты анықтау":

    st.header("♻️ Қоқысты AI арқылы анықтау")

    uploaded_file = st.file_uploader(
        "Қоқыстың суретін жүктеңіз",
        type=["jpg", "jpeg", "png"]
    )

    if uploaded_file is not None:

        image = Image.open(uploaded_file).convert("RGB")

        col1, col2 = st.columns(2)

        with col1:
            st.image(
                image,
                caption="Жүктелген сурет",
                use_container_width=True
            )

        if st.button("🤖 AI арқылы анықтау"):

            with st.spinner("Жасанды интеллект суретті талдап жатыр..."):

                results = model(image, conf=0.25)

                detected = []

                for result in results:

                    for box in result.boxes:

                        obj = model.names[int(box.cls[0])]
                        confidence = float(box.conf[0]) * 100

                        detected.append({
                            "name": obj,
                            "confidence": confidence
                        })

            with col2:

                annotated_image = results[0].plot()

                st.image(
                    annotated_image,
                    caption="AI анықтаған нысандар",
                    use_container_width=True
                )

            if detected:

                st.success("✅ Нысандар анықталды!")

                for item in detected:

                    obj = item["name"]
                    confidence = item["confidence"]

                    category, icon, advice = classify_waste(obj)

                    st.markdown("---")

                    st.subheader(f"{icon} {category}")

                    st.write(f"Анықталған нысан: **{obj}**")

                    st.write(
                        f"AI сенімділігі: **{confidence:.1f}%**"
                    )

                    st.progress(
                        min(int(confidence), 100)
                    )

                    st.info(f"💡 Кеңес: {advice}")

                    st.session_state.history.append({
                        "Уақыты": datetime.now().strftime(
                            "%d.%m.%Y %H:%M"
                        ),
                        "Нысан": obj,
                        "Санаты": category,
                        "Сенімділігі": round(confidence, 1)
                    })

            else:

                st.warning(
                    "Нысан анықталмады. Басқа сурет жүктеп көріңіз."
                )


# -----------------------------
# 3. СТАТИСТИКА
# -----------------------------

elif menu == "📊 Экологиялық статистика":

    st.header("📊 Экологиялық статистика")

    if st.session_state.history:

        df = pd.DataFrame(st.session_state.history)

        col1, col2 = st.columns(2)

        col1.metric(
            "Анықталған нысандар",
            len(df)
        )

        col2.metric(
            "Орташа сенімділік",
            f"{df['Сенімділігі'].mean():.1f}%"
        )

        st.subheader("Қалдықтар статистикасы")

        chart_data = df["Санаты"].value_counts()

        st.bar_chart(chart_data)

        st.subheader("Анықтау тарихы")

        st.dataframe(
            df,
            use_container_width=True
        )

        csv = df.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            "📥 Есепті жүктеу",
            data=csv,
            file_name="ecovision_history.csv",
            mime="text/csv"
        )

        if st.button("🗑 Тарихты тазалау"):

            st.session_state.history = []

            st.rerun()

    else:

        st.info(
            "Әзірге статистика жоқ. Алдымен қоқыстың суретін анықтаңыз."
        )


# -----------------------------
# 4. ЭКОЛОГИЯЛЫҚ КЕҢЕСТЕР
# -----------------------------

elif menu == "💡 Экологиялық кеңестер":

    st.header("💡 Экологиялық кеңестер")

    tips = [
        "♻️ Пластик бөтелкелерді қайта өңдеуге тапсырыңыз.",
        "🌳 Ағаш отырғызып, табиғатты қорғаңыз.",
        "💧 Суды үнемдеп пайдаланыңыз.",
        "🛍️ Бір рет қолданылатын пакеттердің орнына "
        "көп рет қолданылатын сөмке пайдаланыңыз.",
        "📄 Қағазды бөлек жинаңыз.",
        "🌍 Қоршаған ортаны таза ұстаңыз.",
        "🔋 Батареяларды арнайы қабылдау орындарына тапсырыңыз."
    ]

    for tip in tips:

        st.success(tip)


# -----------------------------
# 5. ЖОБА ТУРАЛЫ
# -----------------------------

elif menu == "ℹ️ Жоба туралы":

    st.header("🌱 EcoVision AI жобасы")

    st.write("""
    EcoVision AI — экологиялық мәселелерді шешуге
    бағытталған интеллектуалды платформа.

    Жобаның негізгі мақсаты — жасанды интеллект
    көмегімен қалдықтарды тану және оларды
    дұрыс сұрыптауға көмектесу.
    """)

    st.subheader("Қолданылатын технологиялар")

    st.markdown("""
    - Python
    - Streamlit
    - YOLOv8
    - Pillow
    - Pandas
    """)

    st.success(
        "Біздің мақсатымыз — таза болашаққа үлес қосу! 🌍"
    )


# -----------------------------
# FOOTER
# -----------------------------

st.divider()

st.markdown(
    "<center>🌱 EcoVision AI | Protect Our Planet 🌍</center>",
    unsafe_allow_html=True
)
