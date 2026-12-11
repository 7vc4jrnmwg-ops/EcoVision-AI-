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

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="EcoVision AI",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_PATH = Path("ecovision_history.db")

# =========================================================
# 2. TRANSLATIONS
# =========================================================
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
        "description": "Суретті жүктеңіз: AI таныған нысандарды көрсетіп, сұрыптау жөнінде кеңес береді.",
        "start": "Анықтауды бастау",
        "upload": "Қоқыс немесе заттың суретін жүктеңіз",
        "analyze": "🤖 Суретті талдау",
        "result": "AI анықтау нәтижесі",
        "detected": "Анықталған зат",
        "confidence": "Сенімділік",
        "category": "Сұрыптау санаты",
        "advice": "Экологиялық кеңес",
        "total": "Анықталған нысандар",
        "average": "Орташа сенімділік",
        "download": "📥 Есепті жүктеу",
        "clear": "🗑 Тарихты тазалау",
        "task": "Бүгінгі тапсырма",
        "done": "✅ Орындадым",
        "success": "Жарайсыз! Табиғатқа пайдалы қадам жасадыңыз!",
        "empty": "Әзірге мәлімет жоқ. Алдымен суретті талдаңыз.",
        "mission": "Біздің миссиямыз",
        "technologies": "Қолданылған технологиялар",
        "footer": "Таза болашақ үшін бірге!",
        "bin": "Ұсынылатын жәшік",
        "unknown": "Материалы анықталмады",
        "not_waste": "Бұл нысан қалдық ретінде жіктелмейді.",
        "no_supported": "Бұл суреттен жүйе қолдайтын қалдық нысандары табылмады.",
        "model_error": "Модельді жүктеу мүмкін болмады",
        "threshold": "Анықтау сенімділігінің шегі",
        "limits": "Модельдің шектеулері",
        "tips_intro": "Күнделікті өмірде қолдануға болатын қарапайым экологиялық әдеттер.",
        "challenge_intro": "Бүгін бір экологиялық тапсырманы орындап, өз үлесіңізді қосыңыз.",
        "points": "Жиналған ұпай",
        "reset_challenge": "Тапсырманы қайта бастау",
        "all": "Барлығы",
        "object": "Нысан",
        "category_col": "Санат",
        "time": "Уақыты",
        "confidence_col": "Сенімділік (%)",
        "history_cleared": "Тарих тазаланды.",
        "db_note": "Ескерту: Streamlit Cloud қайта іске қосылғанда жергілікті файлдық деректер қорының сақталуына кепілдік жоқ.",
        "model_note": "Бұл нұсқа дайын YOLOv8n COCO моделін қолданады. Ол барлық қалдықты немесе материал құрамын анықтамайды.",
        "bottle_note": "Модель бөтелкені таныды, бірақ оның пластик не шыны екенін анықтай алмайды. Материалын өзіңіз тексеріңіз.",
        "no_object": "Сенімділік шегінен жоғары нысан табылмады. Басқа сурет немесе төменірек шек қолданып көріңіз.",
        "language": "Тілді таңдаңыз",
        "home_card1": "Сурет арқылы анықтау",
        "home_card2": "Нәтижелер тарихы",
        "home_card3": "Статистика",
        "home_card1_desc": "Сурет жүктеп, модель таныған заттарды көріңіз.",
        "home_card2_desc": "Анықтау нәтижелері дерекқорда сақталады.",
        "home_card3_desc": "Нысандар мен санаттар бойынша қорытындыны қараңыз.",
        "recycle": "Сұрыптау ұсынысы",
        "class_name": "YOLO анықтаған атау",
        "confidence_help": "Шекті көтерсеңіз, сенімділігі төмен болжамдар аз көрсетіледі."
    },

    "ru": {
        "home": "🏠 Главная",
        "detect": "♻️ Определение отходов",
        "stats": "📊 Статистика",
        "history": "🕘 История",
        "challenge": "🏆 Eco Challenge",
        "tips": "💡 Советы",
        "about": "ℹ️ О проекте",
        "welcome": "Добро пожаловать!",
        "subtitle": "Умная экологическая платформа сортировки",
        "description": "Загрузите изображение: AI покажет распознанные объекты и даст совет по сортировке.",
        "start": "Начать распознавание",
        "upload": "Загрузите изображение предмета или отхода",
        "analyze": "🤖 Анализировать изображение",
        "result": "Результат AI",
        "detected": "Обнаруженный объект",
        "confidence": "Уверенность",
        "category": "Категория сортировки",
        "advice": "Экологический совет",
        "total": "Обнаружено объектов",
        "average": "Средняя уверенность",
        "download": "📥 Скачать отчет",
        "clear": "🗑 Очистить историю",
        "task": "Задание дня",
        "done": "✅ Выполнено",
        "success": "Отлично! Вы сделали полезный шаг для природы!",
        "empty": "Пока нет данных. Сначала проанализируйте изображение.",
        "mission": "Наша миссия",
        "technologies": "Используемые технологии",
        "footer": "Вместе к чистому будущему!",
        "bin": "Рекомендуемый контейнер",
        "unknown": "Материал не определен",
        "not_waste": "Этот объект не классифицируется как отход.",
        "no_supported": "На изображении не найдены поддерживаемые системой объекты отходов.",
        "model_error": "Не удалось загрузить модель",
        "threshold": "Порог уверенности распознавания",
        "limits": "Ограничения модели",
        "tips_intro": "Простые экологические привычки для повседневной жизни.",
        "challenge_intro": "Выполните одно экологическое задание сегодня.",
        "points": "Набранные баллы",
        "reset_challenge": "Сбросить задание",
        "all": "Всего",
        "object": "Объект",
        "category_col": "Категория",
        "time": "Время",
        "confidence_col": "Уверенность (%)",
        "history_cleared": "История очищена.",
        "db_note": "Примечание: локальная база данных может не сохраниться после перезапуска Streamlit Cloud.",
        "model_note": "Эта версия использует готовую модель YOLOv8n COCO. Она не распознает все виды отходов и состав материалов.",
        "bottle_note": "Модель распознала бутылку, но не может определить, пластиковая она или стеклянная. Проверьте материал самостоятельно.",
        "no_object": "Объекты выше порога уверенности не найдены. Попробуйте другое изображение или снизьте порог.",
        "language": "Выберите язык",
        "home_card1": "Распознавание по фото",
        "home_card2": "История результатов",
        "home_card3": "Статистика",
        "home_card1_desc": "Загрузите фото и посмотрите распознанные моделью объекты.",
        "home_card2_desc": "Результаты распознавания сохраняются в базе данных.",
        "home_card3_desc": "Просматривайте сводку по объектам и категориям.",
        "recycle": "Рекомендация по сортировке",
        "class_name": "Название YOLO",
        "confidence_help": "При повышении порога будет меньше прогнозов с низкой уверенностью."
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
        "description": "Upload an image: AI will show recognized objects and provide sorting guidance.",
        "start": "Start detection",
        "upload": "Upload an image of an item or waste",
        "analyze": "🤖 Analyze image",
        "result": "AI Detection Result",
        "detected": "Detected object",
        "confidence": "Confidence",
        "category": "Sorting category",
        "advice": "Environmental advice",
        "total": "Detected objects",
        "average": "Average confidence",
        "download": "📥 Download report",
        "clear": "🗑 Clear history",
        "task": "Today's challenge",
        "done": "✅ Completed",
        "success": "Great! You took a helpful step for nature!",
        "empty": "No data yet. Analyze an image first.",
        "mission": "Our mission",
        "technologies": "Technologies used",
        "footer": "Together for a cleaner future!",
        "bin": "Suggested bin",
        "unknown": "Material not identified",
        "not_waste": "This object is not classified as waste.",
        "no_supported": "No waste-related objects supported by this app were found.",
        "model_error": "Could not load the model",
        "threshold": "Detection confidence threshold",
        "limits": "Model limitations",
        "tips_intro": "Simple eco-friendly habits for everyday life.",
        "challenge_intro": "Complete one small environmental task today.",
        "points": "Points earned",
        "reset_challenge": "Reset challenge",
        "all": "Total",
        "object": "Object",
        "category_col": "Category",
        "time": "Time",
        "confidence_col": "Confidence (%)",
        "history_cleared": "History cleared.",
        "db_note": "Note: local database files may not persist after a Streamlit Cloud restart.",
        "model_note": "This version uses the pretrained YOLOv8n COCO model. It does not recognize every waste type or material composition.",
        "bottle_note": "The model recognizes a bottle but cannot tell whether it is plastic or glass. Check the material yourself.",
        "no_object": "No objects above the confidence threshold were found. Try another image or lower the threshold.",
        "language": "Choose language",
        "home_card1": "Image detection",
        "home_card2": "Detection history",
        "home_card3": "Statistics",
        "home_card1_desc": "Upload a photo and view objects recognized by the model.",
        "home_card2_desc": "Detection results are stored in the database.",
        "home_card3_desc": "View summaries by object and category.",
        "recycle": "Sorting recommendation",
        "class_name": "YOLO label",
        "confidence_help": "A higher threshold shows fewer low-confidence predictions."
    }
}

# =========================================================
# 3. SESSION STATE
# =========================================================
defaults = {
    "lang": "kk",
    "page_key": "home",
    "last_result": None,
    "last_file_id": None,
    "challenge_completed": False,
    "challenge_points": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# =========================================================
# 4. DATABASE
# =========================================================
def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                object_name TEXT NOT NULL,
                category TEXT NOT NULL,
                confidence REAL NOT NULL,
                advice TEXT NOT NULL
            )
        """)
        conn.commit()


def save_detection(object_name, category, confidence, advice):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """INSERT INTO detections
               (created_at, object_name, category, confidence, advice)
               VALUES (?, ?, ?, ?, ?)""",
            (
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                object_name,
                category,
                confidence,
                advice
            )
        )
        conn.commit()


def read_history():
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(
            "SELECT * FROM detections ORDER BY id DESC",
            conn
        )


def clear_history():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM detections")
        conn.commit()


init_db()

# =========================================================
# 5. STYLING
# =========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Manrope', sans-serif !important;
}

.stApp {
    background: linear-gradient(135deg, #edf4ff 0%, #f7faff 55%, #eaf2ff 100%);
    color: #17345f;
}

.block-container {
    max-width: 1250px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #102b55, #17477b);
}

[data-testid="stSidebar"] * {
    color: #f5f8ff !important;
}

.hero {
    background: linear-gradient(115deg, #102b55, #1769aa);
    color: #ffffff;
    padding: 30px 28px;
    border-radius: 24px;
    margin-bottom: 20px;
    box-shadow: 0 10px 28px rgba(16, 43, 85, .18);
}

.hero h1, .hero h2, .hero p {
    color: #ffffff !important;
}

.hero h1 {
    font-size: 40px !important;
    font-weight: 800 !important;
    margin: 0;
}

.hero p {
    font-size: 17px !important;
    margin: 8px 0 0 0;
}

h1, h2, h3 {
    color: #153c70 !important;
}

p, label, li {
    color: #284466;
}

.eco-card {
    background: #ffffff;
    border: 1px solid #d7e5f7;
    border-left: 6px solid #2678bd;
    border-radius: 17px;
    padding: 19px 21px;
    margin: 12px 0;
    box-shadow: 0 4px 14px rgba(22, 61, 105, .06);
}

.eco-card h3 {
    color: #153c70 !important;
    margin-top: 0;
}

.eco-card p {
    color: #35516f !important;
}

div.stButton > button {
    background: #1769aa !important;
    color: #ffffff !important;
    border: 1px solid #1769aa !important;
    border-radius: 12px !important;
    min-height: 46px;
    font-weight: 700 !important;
}

div.stButton > button p,
div.stButton > button span,
div.stButton > button div {
    color: #ffffff !important;
}

div.stButton > button:hover {
    background: #102b55 !important;
    border-color: #102b55 !important;
}

div.stDownloadButton > button {
    background: #1769aa !important;
    color: #ffffff !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
}

div.stDownloadButton > button * {
    color: #ffffff !important;
}

[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid #d7e5f7;
    border-radius: 16px;
    padding: 16px;
}

[data-testid="stMetricLabel"] {
    color: #35516f !important;
}

[data-testid="stMetricValue"] {
    color: #153c70 !important;
}

[data-testid="stFileUploader"] {
    background: #f5f9ff;
    border: 2px dashed #8bb7df;
    border-radius: 15px;
    padding: 14px;
}

[data-testid="stFileUploader"] * {
    color: #24496f !important;
}

.stProgress > div > div {
    background-color: #2584c7;
}

div[data-baseweb="select"] * {
    color: #17345f;
}

hr {
    border-color: #d7e5f7;
}

@media(max-width: 768px) {
    .hero h1 {
        font-size: 29px !important;
    }

    .hero {
        padding: 22px 18px;
    }

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# 6. LANGUAGE + NAVIGATION
# =========================================================
LANG_OPTIONS = {
    "🇰🇿 Қазақша": "kk",
    "🇷🇺 Русский": "ru",
    "🇬🇧 English": "en"
}

with st.sidebar:
    st.markdown("## 🌱 EcoVision AI")
    st.caption("Smart Environmental Sorting")

    selected_lang = st.selectbox(
        "🌐 " + TEXT[st.session_state.lang]["language"],
        list(LANG_OPTIONS.keys()),
        index=list(LANG_OPTIONS.values()).index(st.session_state.lang)
    )

    new_lang = LANG_OPTIONS[selected_lang]

    if new_lang != st.session_state.lang:
        st.session_state.lang = new_lang
        st.rerun()

t = TEXT[st.session_state.lang]

NAV = {
    "home": t["home"],
    "detect": t["detect"],
    "stats": t["stats"],
    "history": t["history"],
    "challenge": t["challenge"],
    "tips": t["tips"],
    "about": t["about"]
}

with st.sidebar:
    st.markdown("---")
    st.markdown("### 🌿 NAVIGATION")

    nav_keys = list(NAV.keys())

    current_index = nav_keys.index(st.session_state.page_key)

    selected_page = st.radio(
        "Navigation",
        nav_keys,
        format_func=lambda key: NAV[key],
        index=current_index,
        label_visibility="collapsed"
    )

    st.session_state.page_key = selected_page

    st.markdown("---")
    st.caption("YOLOv8n • Streamlit • SQLite")

page = st.session_state.page_key

# =========================================================
# 7. HEADER
# =========================================================
st.markdown(f"""
<div class="hero">
    <h1>🌱 EcoVision AI</h1>
    <p>{t["subtitle"]}</p>
    <p>Protect Nature • Reduce Waste • Save Our Planet</p>
</div>
""", unsafe_allow_html=True)

# =========================================================
# 8. MODEL
# =========================================================
@st.cache_resource
def load_model():
    custom_path = Path("waste_best.pt")

    if custom_path.exists():
        return YOLO(str(custom_path)), "custom"

    return YOLO("yolov8n.pt"), "coco"


model = None
model_error = None
model_type = None

try:
    model, model_type = load_model()
except Exception as exc:
    model_error = str(exc)

# =========================================================
# 9. OBJECT-TO-WASTE MAPPING
# =========================================================
WASTE_MAP = {
    "book": {
        "category_key": "paper",
        "bin_key": "blue",
        "emoji": "📚",
        "advice": {
            "kk": "Кітап қағаздан жасалған. Құрғақ күйде қағаз жинау ережесіне сай өткізіңіз.",
            "ru": "Книга относится к бумажным изделиям. Сдавайте ее сухой и по местным правилам.",
            "en": "A book is a paper product. Keep it dry and follow local paper recycling rules."
        }
    },

    "banana": {
        "category_key": "organic",
        "bin_key": "brown",
        "emoji": "🍌",
        "advice": {
            "kk": "Банан қабығын органикалық қалдықтарға арналған контейнерге салыңыз, егер ол қолжетімді болса.",
            "ru": "Банановую кожуру можно положить в контейнер для органических отходов, если он доступен.",
            "en": "Place the banana peel in an organic waste collection bin if available."
        }
    },

    "apple": {
        "category_key": "organic",
        "bin_key": "brown",
        "emoji": "🍎",
        "advice": {
            "kk": "Алма органикалық қалдыққа жатады. Жергілікті компост жинау ережесін тексеріңіз.",
            "ru": "Яблоко относится к органическим отходам. Проверьте местные правила компостирования.",
            "en": "An apple is organic waste. Check local compost collection rules."
        }
    },

    "orange": {
        "category_key": "organic",
        "bin_key": "brown",
        "emoji": "🍊",
        "advice": {
            "kk": "Апельсин қабығын органикалық қалдықтарға арналған контейнерге салыңыз, егер ол қолжетімді болса.",
            "ru": "Апельсиновую кожуру можно положить в контейнер для органических отходов, если он доступен.",
            "en": "Place the orange peel in an organic waste collection bin if available."
        }
    },

    "broccoli": {
        "category_key": "organic",
        "bin_key": "brown",
        "emoji": "🥦",
        "advice": {
            "kk": "Көкөніс қалдығын органикалық қалдық ретінде бөлек жинауға болады.",
            "ru": "Овощные остатки можно собирать отдельно как органические отходы.",
            "en": "Vegetable scraps can be collected separately as organic waste."
        }
    },

    "carrot": {
        "category_key": "organic",
        "bin_key": "brown",
        "emoji": "🥕",
        "advice": {
            "kk": "Сәбіз — органикалық қалдық. Компост жинау мүмкіндігін қарастырыңыз.",
            "ru": "Морковь — органический отход. Рассмотрите возможность компостирования.",
            "en": "A carrot is an organic waste. Consider composting where available."
        }
    },

    "sandwich": {
        "category_key": "organic",
        "bin_key": "brown",
        "emoji": "🥪",
        "advice": {
            "kk": "Тағам қалдығын органикалық қалдықтарға арналған контейнерге салыңыз, егер қолжетімді болса.",
            "ru": "Пищевые остатки можно положить в контейнер для органических отходов, если он доступен.",
            "en": "Place food scraps in an organic waste collection bin if available."
        }
    },

    "pizza": {
        "category_key": "organic",
        "bin_key": "brown",
        "emoji": "🍕",
        "advice": {
            "kk": "Тағам қалдығын органикалық қалдықтарға арналған контейнерге салыңыз, егер қолжетімді болса.",
            "ru": "Пищевые остатки можно положить в контейнер для органических отходов, если он доступен.",
            "en": "Place food scraps in an organic waste collection bin if available."
        }
    },

    "donut": {
        "category_key": "organic",
        "bin_key": "brown",
        "emoji": "🍩",
        "advice": {
            "kk": "Тағам қалдығын органикалық қалдықтарға арналған контейнерге салыңыз, егер қолжетімді болса.",
            "ru": "Пищевые остатки можно положить в контейнер для органических отходов, если он доступен.",
            "en": "Place food scraps in an organic waste collection bin if available."
        }
    },

    "cake": {
        "category_key": "organic",
        "bin_key": "brown",
        "emoji": "🍰",
        "advice": {
            "kk": "Тағам қалдығын органикалық қалдықтарға арналған контейнерге салыңыз, егер қолжетімді болса.",
            "ru": "Пищевые остатки можно положить в контейнер для органикалық қалдықтарға арналған контейнерге салыңыз.",
            "en": "Place food scraps in an organic waste collection bin if available."
        }
    }
}

CATEGORY_NAMES = {
    "kk": {
        "paper": "Қағаз",
        "organic": "Органикалық қалдық",
        "unknown": "Материалы анықталмаған"
    },
    "ru": {
        "paper": "Бумага",
        "organic": "Органические отходы",
        "unknown": "Материал не определен"
    },
    "en": {
        "paper": "Paper",
        "organic": "Organic waste",
        "unknown": "Material not identified"
    }
}

BIN_NAMES = {
    "kk": {
        "blue": "Көк жәшік (жергілікті ережені тексеріңіз)",
        "brown": "Қоңыр жәшік (бар болса)",
        "unknown": "Материалын тексеріңіз"
    },
    "ru": {
        "blue": "Синий контейнер (проверьте местные правила)",
        "brown": "Коричневый контейнер (если доступен)",
        "unknown": "Проверьте материал"
    },
    "en": {
        "blue": "Blue bin (check local rules)",
        "brown": "Brown bin (if available)",
        "unknown": "Check the material"
    }
}


def detect_image(image, confidence_threshold):
    predictions = model.predict(
        image,
        conf=confidence_threshold,
        verbose=False
    )

    result = predictions[0]

    annotated = Image.fromarray(
        result.plot()[:, :, ::-1]
    )

    found = []

    if result.boxes is not None:
        for box in result.boxes:
            class_id = int(box.cls[0].item())
            label = model.names[class_id]
            confidence = float(box.conf[0].item())

            if label in WASTE_MAP:
                info = WASTE_MAP[label]

                found.append({
                    "label": label,
                    "category_key": info["category_key"],
                    "bin_key": info["bin_key"],
                    "emoji": info["emoji"],
                    "confidence": confidence,
                    "advice": info["advice"][st.session_state.lang],
                    "is_unknown_material": False
                })

            elif label == "bottle":
                found.append({
                    "label": label,
                    "category_key": "unknown",
                    "bin_key": "unknown",
                    "emoji": "🧴",
                    "confidence": confidence,
                    "advice": t["bottle_note"],
                    "is_unknown_material": True
                })

    return found, annotated

# =========================================================
# 10. HOME PAGE
# =========================================================
if page == "home":

    st.subheader(t["welcome"])
    st.write(t["description"])

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f'<div class="eco-card"><h3>📷 {t["home_card1"]}</h3><p>{t["home_card1_desc"]}</p></div>',
            unsafe_allow_html=True
        )

        if st.button(t["start"], key="home_start", use_container_width=True):
            st.session_state.page_key = "detect"
            st.rerun()

    with col2:
        st.markdown(
            f'<div class="eco-card"><h3>🗂 {t["home_card2"]}</h3><p>{t["home_card2_desc"]}</p></div>',
            unsafe_allow_html=True
        )

        if st.button(t["history"], key="home_history", use_container_width=True):
            st.session_state.page_key = "history"
            st.rerun()

    with col3:
        st.markdown(
            f'<div class="eco-card"><h3>📊 {t["home_card3"]}</h3><p>{t["home_card3_desc"]}</p></div>',
            unsafe_allow_html=True
        )

        if st.button(t["stats"], key="home_stats", use_container_width=True):
            st.session_state.page_key = "stats"
            st.rerun()

    st.markdown(
        f'<div class="eco-card"><h3>🌍 {t["mission"]}</h3><p>{t["description"]}</p></div>',
        unsafe_allow_html=True
    )

    st.info(t["model_note"])

# =========================================================
# 11. DETECTION PAGE
# =========================================================
elif page == "detect":

    st.subheader(t["detect"])
    st.write(t["upload"])

    if model_error:
        st.error(f'{t["model_error"]}: {model_error}')
        st.info("requirements.txt файлын және интернет байланысын тексеріңіз.")
    else:
        uploaded = st.file_uploader(
            t["upload"],
            type=["jpg", "jpeg", "png"],
            key="waste_uploader"
        )

        threshold = st.slider(
            t["threshold"],
            min_value=0.10,
            max_value=0.90,
            value=0.35,
            step=0.05,
            help=t["confidence_help"]
        )

        if uploaded is not None:

            image = Image.open(uploaded).convert("RGB")

            st.image(
                image,
                caption=uploaded.name,
                use_container_width=True
            )

            file_id = f"{uploaded.name}-{uploaded.size}"

            if st.session_state.last_file_id != file_id:
                st.session_state.last_file_id = file_id
                st.session_state.last_result = None

            if st.button(
                t["analyze"],
                type="primary",
                use_container_width=True
            ):

                with st.spinner("AI..."):
                    try:
                        detections, annotated_image = detect_image(
                            image,
                            threshold
                        )

                        st.session_state.last_result = {
                            "file_id": file_id,
                            "detections": detections,
                            "annotated": annotated_image
                        }

                        for item in detections:
                            category_label = CATEGORY_NAMES[
                                st.session_state.lang
                            ][item["category_key"]]

                            save_detection(
                                item["label"],
                                category_label,
                                item["confidence"],
                                item["advice"]
                            )

                    except Exception as exc:
                        st.error(f"Талдау кезінде қате пайда болды: {exc}")

            result_data = st.session_state.last_result

            if result_data and result_data["file_id"] == file_id:

                st.divider()
                st.subheader(t["result"])

                st.image(
                    result_data["annotated"],
                    use_container_width=True
                )

                detections = result_data["detections"]

                if not detections:
                    st.warning(t["no_supported"])
                    st.caption(t["no_object"])

                else:
                    st.success(f'{len(detections)}')

                    for index, item in enumerate(detections, start=1):

                        category_name = CATEGORY_NAMES[
                            st.session_state.lang
                        ][item["category_key"]]

                        bin_name = BIN_NAMES[
                            st.session_state.lang
                        ][item["bin_key"]]

                        st.markdown(f"""
                        <div class="eco-card">
                            <h3>{item["emoji"]} {index}. {category_name}</h3>
                            <p><b>{t["class_name"]}:</b> {item["label"]}</p>
                            <p><b>{t["confidence"]}:</b> {item["confidence"] * 100:.1f}%</p>
                            <p><b>{t["bin"]}:</b> {bin_name}</p>
                            <p><b>{t["advice"]}:</b> {item["advice"]}</p>
                        </div>
                        """, unsafe_allow_html=True)

                        st.progress(item["confidence"])

    st.caption(t["model_note"])

# =========================================================
# 12. STATISTICS PAGE
# =========================================================
elif page == "stats":

    st.subheader(t["stats"])

    df = read_history()

    if df.empty:
        st.info(t["empty"])

    else:
        col1, col2, col3 = st.columns(3)

        col1.metric(t["total"], len(df))

        col2.metric(
            t["average"],
            f'{df["confidence"].mean() * 100:.1f}%'
        )

        col3.metric(
            "Санаттар / Categories",
            df["category"].nunique()
        )

        st.markdown("### 📊 Санаттар бойынша")

        counts = df["category"].value_counts()

        st.bar_chart(counts)

        st.markdown("### 🕘 Соңғы анықтаулар")

        st.dataframe(
            df.head(15),
            use_container_width=True,
            hide_index=True
        )

        csv_data = df.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            t["download"],
            data=csv_data,
            file_name="ecovision_report.csv",
            mime="text/csv",
            use_container_width=True
        )

# =========================================================
# 13. HISTORY PAGE
# =========================================================
elif page == "history":

    st.subheader(t["history"])

    df = read_history()

    if df.empty:
        st.info(t["empty"])

    else:
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        csv_data = df.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            t["download"],
            data=csv_data,
            file_name="ecovision_history.csv",
            mime="text/csv"
        )

        if st.button(t["clear"], type="primary"):
            clear_history()
            st.session_state.last_result = None
            st.success(t["history_cleared"])
            st.rerun()

# =========================================================
# 14. ECO CHALLENGE PAGE
# =========================================================
elif page == "challenge":

    st.subheader(t["challenge"])
    st.write(t["challenge_intro"])

    tasks = {
        "kk": [
            "♻️ Пластикті бөлек жинау туралы ақпарат оқыңыз.",
            "💧 Бүгін суды үнемдеуге тырысыңыз.",
            "🛍️ Дүкенге көп рет қолданылатын сөмке алыңыз.",
            "📄 Қағазды бөлек жинаңыз.",
            "🔋 Батарейканы арнайы қабылдау орнына тапсыру жолын біліңіз."
        ],

        "ru": [
            "♻️ Узнайте, как правильно сортировать пластик.",
            "💧 Постарайтесь экономить воду сегодня.",
            "🛍️ Возьмите в магазин многоразовую сумку.",
            "📄 Соберите бумагу отдельно.",
            "🔋 Узнайте, где принимают использованные батарейки."
        ],

        "en": [
            "♻️ Learn how to sort plastic correctly.",
            "💧 Try to save water today.",
            "🛍️ Take a reusable bag when shopping.",
            "📄 Collect paper separately.",
            "🔋 Find a proper battery collection point."
        ]
    }

    today_task = tasks[st.session_state.lang][
        date.today().toordinal() % len(tasks[st.session_state.lang])
    ]

    st.markdown(
        f'<div class="eco-card"><h3>🌱 {t["task"]}</h3><p>{today_task}</p></div>',
        unsafe_allow_html=True
    )

    if not st.session_state.challenge_completed:

        if st.button(t["done"], type="primary"):
            st.session_state.challenge_completed = True
            st.session_state.challenge_points += 10
            st.rerun()

    else:
        st.success(t["success"])

    st.metric(
        t["points"],
        st.session_state.challenge_points
    )

    if st.button(t["reset_challenge"]):
        st.session_state.challenge_completed = False
        st.rerun()

# =========================================================
# 15. TIPS PAGE
# =========================================================
elif page == "tips":

    st.subheader(t["tips"])
    st.write(t["tips_intro"])

    tips_by_language = {
        "kk": [
            ("♻️ Қалдықты бөлек жинаңыз", "Қағаз, шыны, пластик және органикалық қалдықтарды араластырмай жинаңыз."),
            ("📦 Қағазды құрғақ ұстаңыз", "Ылғал немесе майланған қағазды қабылдау ережесіне сай бөлек тексеріңіз."),
            ("🧴 Қаптаманы босатыңыз", "Қайта өңдеуге өткізер алдында ыдысты босатып, жергілікті талаптарды қараңыз."),
            ("🔋 Батарейканы бөлек тапсырыңыз", "Батарейкаларды кәдімгі қоқысқа тастамаңыз; арнайы қабылдау орнын пайдаланыңыз."),
            ("🛍️ Бірреттік заттарды азайтыңыз", "Қайта қолданылатын сөмке мен су бөтелкесін таңдаңыз."),
            ("🌱 Заттарды қайта пайдаланыңыз", "Жарамды заттарды бірден тастамай, қайта қолдану жолын қарастырыңыз.")
        ],

        "ru": [
            ("♻️ Сортируйте отходы", "Не смешивайте бумагу, стекло, пластик и органические отходы."),
            ("📦 Храните бумагу сухой", "Влажную или жирную бумагу проверяйте по правилам местного приема."),
            ("🧴 Опустошайте упаковку", "Перед сдачей освободите тару и проверьте местные требования."),
            ("🔋 Сдавайте батарейки отдельно", "Не выбрасывайте батарейки в обычный мусор; используйте специальные пункты."),
            ("🛍️ Сократите одноразовые вещи", "Выбирайте многоразовую сумку и бутылку для воды."),
            ("🌱 Используйте вещи повторно", "Подумайте, можно ли повторно использовать вещь перед тем, как выбросить ее.")
        ],

        "en": [
            ("♻️ Sort waste separately", "Keep paper, glass, plastic and organic waste separate."),
            ("📦 Keep paper dry", "Check local rules for wet or greasy paper."),
            ("🧴 Empty packaging", "Empty containers before recycling and check local requirements."),
            ("🔋 Dispose of batteries separately", "Do not put batteries in regular trash; use a designated collection point."),
            ("🛍️ Reduce single-use items", "Choose reusable bags and water bottles."),
            ("🌱 Reuse items", "Consider whether an item can be reused before throwing it away.")
        ]
    }

    for title, body in tips_by_language[st.session_state.lang]:

        st.markdown(
            f'<div class="eco-card"><h3>{title}</h3><p>{body}</p></div>',
            unsafe_allow_html=True
        )

# =========================================================
# 16. ABOUT PAGE
# =========================================================
elif page == "about":

    st.subheader(t["about"])

    st.markdown(
        f'<div class="eco-card"><h3>🌍 {t["mission"]}</h3><p>{t["description"]}</p></div>',
        unsafe_allow_html=True
    )

    st.markdown("### " + t["technologies"])

    technologies = [
        ("🐍 Python", "Негізгі бағдарламалау тілі / Main programming language"),
        ("🖥️ Streamlit", "Веб-интерфейс / Web interface"),
        ("🤖 YOLOv8n", "Нысандарды анықтау / Object detection"),
        ("🖼️ Pillow", "Суреттерді өңдеу / Image processing"),
        ("📊 Pandas", "Кестелер мен статистика / Tables and statistics"),
        ("🗄️ SQLite", "Анықтау тарихын сақтау / Detection history")
    ]

    for name, description in technologies:

        st.markdown(
            f'<div class="eco-card"><h3>{name}</h3><p>{description}</p></div>',
            unsafe_allow_html=True
        )

    st.markdown("### " + t["limits"])

    st.warning(t["model_note"])

    st.write(
        "YOLOv8n COCO моделіндегі 80 жалпы нысан класын таниды. "
        "Ол бөтелкенің пластик не шыны екенін, металл құрамын немесе "
        "материалдың нақты түрін анықтамайды. Сондықтан жүйе тек "
        "сенімді сәйкестіктерді көрсетеді; белгісіз материалға нақты жәшік ұсынбайды."
    )

# =========================================================
# 17. FOOTER
# =========================================================
st.divider()

st.markdown(
    f"""
    <div style="text-align:center; padding:18px 8px;">
        <h3 style="color:#153c70 !important;">🌱 EcoVision AI</h3>
        <p style="color:#45617f !important;">{t["footer"]}</p>
        <p style="color:#6b829d !important;">Artificial Intelligence for a Cleaner Future 🌍</p>
    </div>
    """,
    unsafe_allow_html=True
)
