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
import sqlite3
from datetime import datetime, date
from pathlib import Path

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="EcoVision AI",
    page_icon="🌱",
    layout="wide"
)

DB_PATH = "ecovision_history.db"

# =====================================================
# 2. TRANSLATIONS
# =====================================================

TEXT = {
    "kk": {
        "home": "🏠 Басты бет",
        "detect": "♻️ Қоқысты анықтау",
        "stats": "📊 Статистика",
        "history": "🕘 Тарих",
        "challenge": "🏆 Eco Challenge",
        "tips": "💡 Кеңестер",
        "about": "ℹ️ Жоба туралы",
        "welcome": "Қош келдіңіз!",
        "subtitle": "Ақылды экологиялық сұрыптау платформасы",
        "description": "Суретті жүктеңіз. AI нысандарды анықтап, сұрыптау бойынша кеңес береді.",
        "start": "Анықтауды бастау",
        "upload": "Суретті жүктеңіз",
        "analyze": "🤖 Суретті талдау",
        "result": "Анықтау нәтижесі",
        "total": "Барлық анықтаулар",
        "average": "Орташа сенімділік",
        "download": "📥 Есепті жүктеу",
        "clear": "🗑 Тарихты тазалау",
        "task": "Бүгінгі тапсырма",
        "done": "✅ Орындадым",
        "success": "Жарайсыз! Табиғатқа пайдалы қадам жасадыңыз!",
        "empty": "Әзірге мәлімет жоқ.",
        "mission": "Біздің миссиямыз",
        "technologies": "Қолданылған технологиялар",
        "footer": "Таза болашақ үшін бірге!",
        "confidence": "Сенімділік",
        "category": "Санат",
        "advice": "Экологиялық кеңес",
        "bin": "Ұсынылатын контейнер",
        "language": "Тілді таңдаңыз",
        "threshold": "Анықтау сенімділігінің шегі",
        "model_note": "YOLOv8n барлық қалдық түрін немесе материал құрамын анықтай алмайды.",
        "bottle_note": "Бөтелке анықталды, бірақ оның пластик немесе шыны екені белгісіз.",
        "no_object": "Қолдау көрсетілетін нысандар табылмады.",
        "history_title": "Анықтау тарихы",
        "stats_title": "Жалпы статистика",
        "tips_intro": "Күнделікті өмірге арналған экологиялық кеңестер.",
        "points": "Жиналған ұпай",
        "about_text": "EcoVision AI — қалдықтарды анықтауға және экологиялық сұрыптау мәдениетін дамытуға арналған жоба."
    },

    "ru": {
        "home": "🏠 Главная",
        "detect": "♻️ Распознавание отходов",
        "stats": "📊 Статистика",
        "history": "🕘 История",
        "challenge": "🏆 Eco Challenge",
        "tips": "💡 Советы",
        "about": "ℹ️ О проекте",
        "welcome": "Добро пожаловать!",
        "subtitle": "Умная экологическая платформа сортировки",
        "description": "Загрузите изображение. AI распознает объекты и даст рекомендации.",
        "start": "Начать распознавание",
        "upload": "Загрузите изображение",
        "analyze": "🤖 Анализировать",
        "result": "Результат распознавания",
        "total": "Всего распознаваний",
        "average": "Средняя уверенность",
        "download": "📥 Скачать отчет",
        "clear": "🗑 Очистить историю",
        "task": "Задание дня",
        "done": "✅ Выполнено",
        "success": "Отлично! Вы помогаете природе!",
        "empty": "Пока нет данных.",
        "mission": "Наша миссия",
        "technologies": "Используемые технологии",
        "footer": "Вместе к чистому будущему!",
        "confidence": "Уверенность",
        "category": "Категория",
        "advice": "Экологический совет",
        "bin": "Рекомендуемый контейнер",
        "language": "Выберите язык",
        "threshold": "Порог уверенности",
        "model_note": "YOLOv8n не определяет все виды отходов и состав материалов.",
        "bottle_note": "Бутылка распознана, но ее материал неизвестен.",
        "no_object": "Поддерживаемые объекты не найдены.",
        "history_title": "История распознавания",
        "stats_title": "Общая статистика",
        "tips_intro": "Экологические советы для повседневной жизни.",
        "points": "Набранные баллы",
        "about_text": "EcoVision AI — проект для распознавания отходов и развития культуры сортировки."
    },

    "en": {
        "home": "🏠 Home",
        "detect": "♻️ Waste Detection",
        "stats": "📊 Statistics",
        "history": "🕘 History",
        "challenge": "🏆 Eco Challenge",
        "tips": "💡 Tips",
        "about": "ℹ️ About",
        "welcome": "Welcome!",
        "subtitle": "Smart Environmental Sorting Platform",
        "description": "Upload an image. AI detects objects and provides sorting recommendations.",
        "start": "Start detection",
        "upload": "Upload an image",
        "analyze": "🤖 Analyze",
        "result": "Detection results",
        "total": "Total detections",
        "average": "Average confidence",
        "download": "📥 Download report",
        "clear": "🗑 Clear history",
        "task": "Daily challenge",
        "done": "✅ Completed",
        "success": "Great! You are helping nature!",
        "empty": "No data available yet.",
        "mission": "Our mission",
        "technologies": "Technologies used",
        "footer": "Together for a cleaner future!",
        "confidence": "Confidence",
        "category": "Category",
        "advice": "Eco advice",
        "bin": "Suggested bin",
        "language": "Choose language",
        "threshold": "Confidence threshold",
        "model_note": "YOLOv8n cannot identify every waste type or material composition.",
        "bottle_note": "A bottle was detected, but its material is unknown.",
        "no_object": "No supported objects found.",
        "history_title": "Detection history",
        "stats_title": "General statistics",
        "tips_intro": "Environmental tips for everyday life.",
        "points": "Points earned",
        "about_text": "EcoVision AI is a project for waste detection and environmental sorting awareness."
    }
}

# =====================================================
# 3. SESSION STATE
# =====================================================

if "lang" not in st.session_state:
    st.session_state.lang = "kk"

if "page" not in st.session_state:
    st.session_state.page = "home"

if "challenge_points" not in st.session_state:
    st.session_state.challenge_points = 0

if "challenge_done" not in st.session_state:
    st.session_state.challenge_done = False

if "last_result" not in st.session_state:
    st.session_state.last_result = None

t = TEXT[st.session_state.lang]

# =====================================================
# 4. DATABASE
# =====================================================

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT,
                object_name TEXT,
                category TEXT,
                confidence REAL,
                advice TEXT
            )
        """)
        conn.commit()


def save_detection(name, category, confidence, advice):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO detections
            (created_at, object_name, category, confidence, advice)
            VALUES (?, ?, ?, ?, ?)
        """, (
            datetime.now().strftime("%d.%m.%Y %H:%M"),
            name,
            category,
            confidence,
            advice
        ))
        conn.commit()


def get_history():
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(
            "SELECT * FROM detections ORDER BY id DESC",
            conn
        )


def delete_history():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM detections")
        conn.commit()


init_db()

# =====================================================
# 5. DESIGN AND CSS
# =====================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Roboto', Arial, sans-serif !important;
}

.stApp {
    background: #f2f6fc;
    color: #17345f;
}

.block-container {
    max-width: 1250px;
    padding-top: 25px;
}

h1, h2, h3, h4 {
    color: #173b68 !important;
    font-weight: 700 !important;
}

p, label, li {
    color: #263f5c !important;
    font-size: 16px !important;
}

.hero {
    background: linear-gradient(120deg, #102b55, #1769aa);
    padding: 35px;
    border-radius: 22px;
    margin-bottom: 25px;
    color: white !important;
}

.hero h1 {
    color: white !important;
    font-size: 38px !important;
}

.hero p {
    color: white !important;
    font-size: 17px !important;
}

.eco-card {
    background: #ffffff;
    border: 1px solid #d9e5f3;
    border-left: 6px solid #2479bd;
    border-radius: 17px;
    padding: 22px;
    margin-bottom: 15px;
    box-shadow: 0 4px 15px rgba(20,50,90,0.07);
}

.eco-card h3 {
    color: #173b68 !important;
}

.eco-card p {
    color: #263f5c !important;
}

div.stButton > button {
    background: #1769aa !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    min-height: 45px;
    font-weight: 700 !important;
}

div.stButton > button p {
    color: white !important;
}

div.stButton > button:hover {
    background: #102b55 !important;
}

div.stDownloadButton > button {
    background: #1769aa !important;
    color: white !important;
    border-radius: 12px !important;
}

div.stDownloadButton > button p {
    color: white !important;
}

[data-testid="stSidebar"] {
    background: #102b55;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #d9e5f3;
    border-radius: 15px;
    padding: 15px;
}

[data-testid="stMetricLabel"] {
    color: #35516f !important;
}

[data-testid="stMetricValue"] {
    color: #173b68 !important;
}

[data-testid="stFileUploader"] {
    background: white;
    border: 2px dashed #8bb7df;
    border-radius: 15px;
    padding: 15px;
}

[data-testid="stFileUploader"] * {
    color: #173b68 !important;
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# 6. LANGUAGE AND MENU
# =====================================================

with st.sidebar:

    st.markdown("## 🌱 EcoVision AI")

    language = st.selectbox(
        t["language"],
        ["🇰🇿 Қазақша", "🇷🇺 Русский", "🇬🇧 English"],
        index=["kk", "ru", "en"].index(st.session_state.lang)
    )

    lang_map = {
        "🇰🇿 Қазақша": "kk",
        "🇷🇺 Русский": "ru",
        "🇬🇧 English": "en"
    }

    if lang_map[language] != st.session_state.lang:
        st.session_state.lang = lang_map[language]
        st.rerun()

    t = TEXT[st.session_state.lang]

    st.markdown("---")
    st.markdown("### NAVIGATION")

    menu = {
        "home": t["home"],
        "detect": t["detect"],
        "stats": t["stats"],
        "history": t["history"],
        "challenge": t["challenge"],
        "tips": t["tips"],
        "about": t["about"]
    }

    selected = st.radio(
        "Menu",
        list(menu.keys()),
        format_func=lambda x: menu[x],
        index=list(menu.keys()).index(st.session_state.page),
        label_visibility="collapsed"
    )

    st.session_state.page = selected

# =====================================================
# 7. HEADER
# =====================================================

st.markdown(f"""
<div class="hero">
    <h1>🌱 EcoVision AI</h1>
    <p>{t["subtitle"]}</p>
    <p>Artificial Intelligence for a Cleaner Future</p>
</div>
""", unsafe_allow_html=True)

# =====================================================
# 8. YOLO MODEL
# =====================================================

@st.cache_resource
def load_model():
    if Path("waste_best.pt").exists():
        return YOLO("waste_best.pt")

    return YOLO("yolov8n.pt")


model = None
model_error = None

try:
    model = load_model()
except Exception as e:
    model_error = str(e)

# =====================================================
# 9. OBJECT CLASSIFICATION
# =====================================================

WASTE_MAP = {
    "apple": {
        "category": "Органикалық қалдық",
        "advice": "Алма қалдығын компостқа өткізуге болады.",
        "emoji": "🍎"
    },
    "banana": {
        "category": "Органикалық қалдық",
        "advice": "Банан қабығын органикалық қалдық ретінде жинаңыз.",
        "emoji": "🍌"
    },
    "orange": {
        "category": "Органикалық қалдық",
        "advice": "Апельсин қабығын компостқа өткізуге болады.",
        "emoji": "🍊"
    },
    "broccoli": {
        "category": "Органикалық қалдық",
        "advice": "Көкөніс қалдықтарын бөлек жинауға болады.",
        "emoji": "🥦"
    },
    "carrot": {
        "category": "Органикалық қалдық",
        "advice": "Сәбіз қалдығын органикалық қалдық ретінде жинаңыз.",
        "emoji": "🥕"
    },
    "book": {
        "category": "Қағаз",
        "advice": "Құрғақ кітапты қағаз жинау ережесіне сай өткізіңіз.",
        "emoji": "📚"
    },
    "pizza": {
        "category": "Органикалық қалдық",
        "advice": "Тағам қалдығын бөлек жинаңыз.",
        "emoji": "🍕"
    },
    "sandwich": {
        "category": "Органикалық қалдық",
        "advice": "Тағам қалдығын компостқа өткізуге болады.",
        "emoji": "🥪"
    },
    "donut": {
        "category": "Органикалық қалдық",
        "advice": "Тағам қалдығын бөлек жинаңыз.",
        "emoji": "🍩"
    },
    "cake": {
        "category": "Органикалық қалдық",
        "advice": "Тағам қалдығын бөлек жинаңыз.",
        "emoji": "🍰"
    }
}


def detect_objects(image, threshold):

    results = model.predict(
        image,
        conf=threshold,
        verbose=False
    )

    result = results[0]

    annotated = Image.fromarray(
        result.plot()[:, :, ::-1]
    )

    detected = []

    if result.boxes is not None:

        for box in result.boxes:

            class_id = int(box.cls[0].item())
            name = model.names[class_id]
            confidence = float(box.conf[0].item())

            if name in WASTE_MAP:

                info = WASTE_MAP[name]

                detected.append({
                    "name": name,
                    "category": info["category"],
                    "advice": info["advice"],
                    "emoji": info["emoji"],
                    "confidence": confidence
                })

            elif name == "bottle":

                detected.append({
                    "name": name,
                    "category": "Материалы анықталмаған",
                    "advice": t["bottle_note"],
                    "emoji": "🧴",
                    "confidence": confidence
                })

    return detected, annotated

# =====================================================
# 10. HOME PAGE
# =====================================================

if st.session_state.page == "home":

    st.subheader(t["welcome"])
    st.write(t["description"])

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="eco-card">
            <h3>📷 Суретті анықтау</h3>
            <p>Жасанды интеллект арқылы нысандарды тану.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(t["start"], use_container_width=True):
            st.session_state.page = "detect"
            st.rerun()

    with col2:
        st.markdown("""
        <div class="eco-card">
            <h3>🕘 Анықтау тарихы</h3>
            <p>Алдыңғы нәтижелерді сақтау және қарау.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(t["history"], use_container_width=True):
            st.session_state.page = "history"
            st.rerun()

    with col3:
        st.markdown("""
        <div class="eco-card">
            <h3>📊 Статистика</h3>
            <p>Нәтижелер бойынша диаграммалар мен есептер.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(t["stats"], use_container_width=True):
            st.session_state.page = "stats"
            st.rerun()

    st.markdown(f"""
    <div class="eco-card">
        <h3>🌍 {t["mission"]}</h3>
        <p>{t["about_text"]}</p>
    </div>
    """, unsafe_allow_html=True)

    st.info(t["model_note"])

# =====================================================
# 11. DETECTION PAGE
# =====================================================

elif st.session_state.page == "detect":

    st.subheader(t["detect"])

    if model_error:
        st.error(t["model_error"] + ": " + model_error)

    else:

        uploaded = st.file_uploader(
            t["upload"],
            type=["jpg", "jpeg", "png"]
        )

        threshold = st.slider(
            t["threshold"],
            0.1,
            0.9,
            0.35,
            0.05
        )

        if uploaded:

            image = Image.open(uploaded).convert("RGB")

            st.image(
                image,
                caption="Жүктелген сурет",
                use_container_width=True
            )

            if st.button(t["analyze"], use_container_width=True):

                with st.spinner("AI суретті талдап жатыр..."):

                    try:

                        detected, annotated = detect_objects(
                            image,
                            threshold
                        )

                        st.session_state.last_result = {
                            "detected": detected,
                            "annotated": annotated
                        }

                        for item in detected:

                            save_detection(
                                item["name"],
                                item["category"],
                                item["confidence"],
                                item["advice"]
                            )

                    except Exception as e:
                        st.error(str(e))

            if st.session_state.last_result:

                result = st.session_state.last_result

                st.divider()
                st.subheader(t["result"])

                st.image(
                    result["annotated"],
                    use_container_width=True
                )

                if not result["detected"]:
                    st.warning(t["no_object"])

                for item in result["detected"]:

                    st.markdown(f"""
                    <div class="eco-card">
                        <h3>{item["emoji"]} {item["name"]}</h3>
                        <p><b>{t["category"]}:</b> {item["category"]}</p>
                        <p><b>{t["confidence"]}:</b> {item["confidence"] * 100:.1f}%</p>
                        <p><b>{t["advice"]}:</b> {item["advice"]}</p>
                    </div>
                    """, unsafe_allow_html=True)

                    st.progress(item["confidence"])

    st.caption(t["model_note"])

# =====================================================
# 12. STATISTICS PAGE
# =====================================================

elif st.session_state.page == "stats":

    st.subheader(t["stats_title"])

    df = get_history()

    if df.empty:

        st.info(t["empty"])

        st.markdown("""
        <div class="eco-card">
            <h3>📊 Статистика қалай жұмыс істейді?</h3>
            <p>Суретті талдағаннан кейін нысандар саны, санаттар және орташа сенімділік автоматты түрде есептеледі.</p>
        </div>
        """, unsafe_allow_html=True)

    else:

        col1, col2, col3 = st.columns(3)

        col1.metric(t["total"], len(df))

        col2.metric(
            t["average"],
            f'{df["confidence"].mean() * 100:.1f}%'
        )

        col3.metric(
            "Санаттар саны",
            df["category"].nunique()
        )

        st.markdown("### Санаттар бойынша диаграмма")

        st.bar_chart(df["category"].value_counts())

        st.markdown("### Соңғы анықтаулар")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        csv = df.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            t["download"],
            csv,
            "ecovision_statistics.csv",
            "text/csv"
        )

# =====================================================
# 13. HISTORY PAGE
# =====================================================

elif st.session_state.page == "history":

    st.subheader(t["history_title"])

    df = get_history()

    if df.empty:

        st.info(t["empty"])

        st.markdown("""
        <div class="eco-card">
            <h3>🕘 Анықтау тарихы</h3>
            <p>Бұл бөлімде суретті талдағаннан кейін анықталған нысандар, санаттар, сенімділік көрсеткіші және уақыты сақталады.</p>
            <p>Алғашқы суретті жүктеп, AI арқылы талдауды бастаңыз.</p>
        </div>
        """, unsafe_allow_html=True)

    else:

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        csv = df.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            t["download"],
            csv,
            "ecovision_history.csv",
            "text/csv"
        )

        if st.button(t["clear"]):

            delete_history()
            st.success("Тарих тазаланды!")
            st.rerun()

# =====================================================
# 14. ECO CHALLENGE PAGE
# =====================================================

elif st.session_state.page == "challenge":

    st.subheader(t["challenge"])
    st.write("Күн сайын бір экологиялық тапсырманы орындаңыз!")

    tasks = [
        "♻️ Пластикті бөлек жинаңыз.",
        "💧 Суды үнемдеңіз.",
        "🛍️ Қайта қолданылатын сөмке пайдаланыңыз.",
        "📄 Қағазды бөлек жинаңыз.",
        "🌱 Ағаш немесе гүл отырғызыңыз.",
        "🔋 Батарейканы арнайы қабылдау орнына өткізу жолын біліңіз."
    ]

    task = tasks[date.today().toordinal() % len(tasks)]

    st.markdown(f"""
    <div class="eco-card">
        <h3>🌱 {t["task"]}</h3>
        <p>{task}</p>
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.challenge_done:

        if st.button(t["done"]):

            st.session_state.challenge_done = True
            st.session_state.challenge_points += 10

            st.success(t["success"])
            st.rerun()

    else:

        st.success(t["success"])

    st.metric(
        t["points"],
        st.session_state.challenge_points
    )

    if st.button("🔄 Қайта бастау"):

        st.session_state.challenge_done = False
        st.rerun()

# =====================================================
# 15. TIPS PAGE
# =====================================================

elif st.session_state.page == "tips":

    st.subheader(t["tips"])
    st.write(t["tips_intro"])

    tips = [
        ("♻️ Қалдықтарды сұрыптау",
         "Қағаз, пластик, шыны және органикалық қалдықтарды бөлек жинаңыз."),

        ("💧 Суды үнемдеу",
         "Суды қажетсіз ағызбаңыз және суды үнемдеп пайдаланыңыз."),

        ("🛍️ Қайта қолданылатын сөмке",
         "Бірреттік пакеттердің орнына көп рет қолданылатын сөмке таңдаңыз."),

        ("🔋 Батарейкаларды бөлек жинау",
         "Батарейкаларды кәдімгі қоқысқа тастамай, арнайы қабылдау орнына өткізіңіз."),

        ("📦 Қағазды қайта өңдеу",
         "Қағазды құрғақ күйде сақтап, арнайы жинау орындарына өткізіңіз."),

        ("🌳 Табиғатты қорғау",
         "Ағаш отырғызыңыз, айналаны таза ұстаңыз және табиғатқа зиян келтірмеңіз.")
    ]

    for title, description in tips:

        st.markdown(f"""
        <div class="eco-card">
            <h3>{title}</h3>
            <p>{description}</p>
        </div>
        """, unsafe_allow_html=True)

# =====================================================
# 16. ABOUT PAGE
# =====================================================

elif st.session_state.page == "about":

    st.subheader(t["about"])

    st.markdown(f"""
    <div class="eco-card">
        <h3>🌍 {t["mission"]}</h3>
        <p>{t["about_text"]}</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### " + t["technologies"])

    technologies = [
        ("🐍 Python", "Бағдарламалау тілі"),
        ("🖥️ Streamlit", "Веб-интерфейс құру"),
        ("🤖 YOLOv8", "Жасанды интеллект арқылы нысандарды анықтау"),
        ("🖼️ Pillow", "Суреттерді өңдеу"),
        ("📊 Pandas", "Мәліметтерді талдау"),
        ("🗄️ SQLite", "Анықтау тарихын сақтау")
    ]

    for title, description in technologies:

        st.markdown(f"""
        <div class="eco-card">
            <h3>{title}</h3>
            <p>{description}</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### " + t["model_note"])

    st.info(
        "YOLOv8n — алдын ала оқытылған модель. "
        "Ол барлық материалдарды ажыратпайды. "
        "Мысалы, бөтелкенің пластик немесе шыны екенін нақты анықтай алмайды."
    )

# =====================================================
# 17. FOOTER
# =====================================================

st.divider()

st.markdown(f"""
<div style="
    background: linear-gradient(120deg, #102b55, #1769aa);
    padding: 25px;
    border-radius: 20px;
    text-align: center;
">
    <h2 style="color:white !important;">🌱 EcoVision AI</h2>
    <p style="color:white !important;">{t["footer"]}</p>
    <p style="color:white !important;">Artificial Intelligence for a Cleaner Future</p>
</div>
""", unsafe_allow_html=True)
