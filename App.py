import streamlit as st
import pandas as pd
import os
import sqlite3
from datetime import datetime
from PIL import Image
from ultralytics import YOLO

# ==========================================
# 1. PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="EcoVision AI",
    page_icon="🌱",
    layout="wide"
)

# ==========================================
# 2. SESSION STATE
# ==========================================

defaults = {
    "page": "Басты бет",
    "lang": "kk",
    "history": [],
    "last_result": [],
    "challenge_points": 0,
    "completed_tasks": [],
    "challenge_date": str(datetime.now().date())
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ==========================================
# 3. LANGUAGE
# ==========================================

LANG = {
    "kk": {
        "home": "🏠 Басты бет",
        "detect": "♻️ Қоқысты анықтау",
        "stats": "📊 Статистика",
        "history": "🕘 Анықтау тарихы",
        "challenge": "🏆 Eco Challenge",
        "tips": "💡 Кеңестер",
        "about": "ℹ️ Жоба туралы",
        "welcome": "Қош келдіңіз!",
        "subtitle": "Ақылды экологиялық сұрыптау платформасы",
        "description": "Жасанды интеллект көмегімен қалдықтарды анықтап, дұрыс сұрыптаңыз.",
        "upload": "Қоқыстың суретін жүктеңіз",
        "camera": "Немесе камера арқылы сурет түсіріңіз",
        "analyze": "🤖 Қоқысты анықтау",
        "result": "AI анықтау нәтижесі",
        "object": "Анықталған зат",
        "confidence": "Сенімділік",
        "category": "Қалдық санаты",
        "advice": "Ұсыныс",
        "bin": "Сізге қажетті қоқыс жәшігі",
        "total": "Жалпы анықталған заттар",
        "average": "Орташа сенімділік",
        "categories": "Қалдық санаттары",
        "download": "📥 Есепті жүктеу",
        "clear": "🗑 Тарихты тазалау",
        "empty": "Әзірге анықтау тарихы жоқ. Алдымен сурет жүктеп көріңіз.",
        "task": "Бүгінгі экологиялық тапсырма",
        "done": "✅ Тапсырманы орындадым",
        "success": "Жарайсыз! Сізге 10 Eco ұпай қосылды!",
        "points": "Жинаған ұпайларыңыз",
        "mission": "Біздің миссиямыз",
        "technology": "Қолданылған технологиялар",
        "footer": "Таза болашақ үшін бірге!",
        "plastic": "Пластик",
        "paper": "Қағаз",
        "glass": "Шыны",
        "metal": "Металл",
        "organic": "Органикалық қалдық",
        "other": "Басқа зат",
        "unknown": "Материалды нақтылау қажет",
        "tips_title": "Экологиялық кеңестер",
        "history_info": "Бұл бөлімде сіз анықтаған қалдықтардың тарихы сақталады.",
        "no_stats": "Статистика әзірге жоқ. Қоқыс суретін анықтаңыз.",
        "language": "🌐 Тілді таңдау",
        "project": "EcoVision AI — жасанды интеллект көмегімен қалдықтарды анықтап, оларды дұрыс сұрыптауға көмектесетін экологиялық платформа."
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
        "description": "Определяйте и сортируйте отходы с помощью искусственного интеллекта.",
        "upload": "Загрузите изображение отходов",
        "camera": "Или сделайте фото камерой",
        "analyze": "🤖 Определить отходы",
        "result": "Результат AI",
        "object": "Обнаруженный объект",
        "confidence": "Уверенность",
        "category": "Категория",
        "advice": "Рекомендация",
        "bin": "Подходящий контейнер",
        "total": "Всего объектов",
        "average": "Средняя уверенность",
        "categories": "Категории отходов",
        "download": "📥 Скачать отчет",
        "clear": "🗑 Очистить историю",
        "empty": "История пока пуста. Сначала загрузите изображение.",
        "task": "Экологическое задание дня",
        "done": "✅ Выполнено",
        "success": "Отлично! Вам начислено 10 Eco баллов!",
        "points": "Ваши баллы",
        "mission": "Наша миссия",
        "technology": "Используемые технологии",
        "footer": "Вместе к чистому будущему!",
        "plastic": "Пластик",
        "paper": "Бумага",
        "glass": "Стекло",
        "metal": "Металл",
        "organic": "Органические отходы",
        "other": "Другой объект",
        "unknown": "Необходимо уточнить материал",
        "tips_title": "Экологические советы",
        "history_info": "Здесь сохраняется история ваших обнаружений.",
        "no_stats": "Статистики пока нет. Загрузите изображение.",
        "language": "🌐 Выберите язык",
        "project": "EcoVision AI — экологическая платформа для определения и сортировки отходов с помощью искусственного интеллекта."
    },

    "en": {
        "home": "🏠 Home",
        "detect": "♻️ Waste Detection",
        "stats": "📊 Statistics",
        "history": "🕘 Detection History",
        "challenge": "🏆 Eco Challenge",
        "tips": "💡 Tips",
        "about": "ℹ️ About",
        "welcome": "Welcome!",
        "subtitle": "Smart Environmental Sorting Platform",
        "description": "Identify and sort waste using artificial intelligence.",
        "upload": "Upload waste image",
        "camera": "Or take a photo",
        "analyze": "🤖 Detect Waste",
        "result": "AI Detection Result",
        "object": "Detected object",
        "confidence": "Confidence",
        "category": "Category",
        "advice": "Recommendation",
        "bin": "Recommended bin",
        "total": "Total detected objects",
        "average": "Average confidence",
        "categories": "Waste categories",
        "download": "📥 Download Report",
        "clear": "🗑 Clear History",
        "empty": "No history yet. Upload an image first.",
        "task": "Today's Eco Challenge",
        "done": "✅ Completed",
        "success": "Great! You received 10 Eco points!",
        "points": "Your points",
        "mission": "Our Mission",
        "technology": "Technologies Used",
        "footer": "Together for a cleaner future!",
        "plastic": "Plastic",
        "paper": "Paper",
        "glass": "Glass",
        "metal": "Metal",
        "organic": "Organic Waste",
        "other": "Other object",
        "unknown": "Material needs verification",
        "tips_title": "Environmental Tips",
        "history_info": "Your detection history is stored here.",
        "no_stats": "No statistics yet. Upload an image.",
        "language": "🌐 Select language",
        "project": "EcoVision AI is an environmental platform that helps identify and sort waste using artificial intelligence."
    }
}

lang_names = {
    "🇰🇿 Қазақша": "kk",
    "🇷🇺 Русский": "ru",
    "🇬🇧 English": "en"
}

# ==========================================
# 4. LANGUAGE SELECTOR
# ==========================================

selected = st.sidebar.selectbox(
    "🌐 Language / Тіл",
    list(lang_names.keys()),
    index=list(lang_names.values()).index(st.session_state.lang)
)

if lang_names[selected] != st.session_state.lang:
    st.session_state.lang = lang_names[selected]
    st.rerun()

t = LANG[st.session_state.lang]

# ==========================================
# 5. DESIGN
# ==========================================

st.markdown("""
<style>

@import url(
'https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700;800&display=swap'
);

html, body, [class*="css"] {
    font-family: 'Roboto', sans-serif !important;
}

.stApp {
    background: linear-gradient(
        135deg,
        #E3F3E7,
        #FFFFFF,
        #D9EFDF
    );
}

.block-container {
    background: white;
    border-radius: 20px;
    padding: 2rem !important;
    margin-top: 1rem;
    box-shadow: 0 5px 25px rgba(0,0,0,0.08);
}

/* HEADINGS */

h1 {
    color: #14532D !important;
    font-weight: 800 !important;
}

h2, h3 {
    color: #166534 !important;
    font-weight: 700 !important;
}

/* TEXT */

p, label, li {
    color: #263B2D !important;
}

/* BUTTONS: WHITE FONT */

.stButton > button {
    background-color: #198754 !important;
    color: #FFFFFF !important;
    border: 2px solid #198754 !important;
    border-radius: 13px !important;
    min-height: 52px !important;
    font-size: 17px !important;
    font-weight: 700 !important;
}

.stButton > button p,
.stButton > button span,
.stButton > button div {
    color: #FFFFFF !important;
}

.stButton > button:hover {
    background-color: #126B40 !important;
    border-color: #126B40 !important;
}

/* DOWNLOAD BUTTON */

.stDownloadButton > button {
    background: #176B40 !important;
    color: white !important;
}

.stDownloadButton > button p {
    color: white !important;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #E1F2E5 !important;
}

[data-testid="stSidebar"] * {
    color: #14532D !important;
}

/* CARDS */

.eco-card {
    background: #EAF7ED;
    border: 1px solid #C4E5CC;
    border-left: 6px solid #198754;
    border-radius: 15px;
    padding: 20px;
    margin: 12px 0;
}

.eco-card h3 {
    color: #14532D !important;
}

.eco-card p {
    color: #263B2D !important;
}

/* METRICS */

[data-testid="stMetric"] {
    background: #EAF7ED;
    padding: 15px;
    border-radius: 14px;
    border: 1px solid #C4E5CC;
}

[data-testid="stMetricValue"] {
    color: #14532D !important;
}

/* FILE UPLOADER */

[data-testid="stFileUploader"] {
    background: #F0F9F2;
    border: 2px dashed #69A77C;
    border-radius: 15px;
    padding: 15px;
}

[data-testid="stFileUploader"] * {
    color: #14532D !important;
}

/* MOBILE */

@media(max-width:768px) {
    .block-container {
        padding: 1rem !important;
    }

    h1 {
        font-size: 28px !important;
    }
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# 6. DATABASE
# ==========================================

# SQLite арқылы анықтау тарихын сақтау

DB_NAME = "ecovision.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            object TEXT,
            category TEXT,
            confidence REAL
        )
    """)

    conn.commit()
    conn.close()

def save_detection(obj, category, confidence):
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        INSERT INTO detections
        (date, object, category, confidence)
        VALUES (?, ?, ?, ?)
    """, (
        datetime.now().strftime("%d.%m.%Y %H:%M"),
        obj,
        category,
        confidence
    ))

    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect(DB_NAME)

    df = pd.read_sql_query(
        "SELECT * FROM detections ORDER BY id DESC",
        conn
    )

    conn.close()
    return df

def clear_history():
    conn = sqlite3.connect(DB_NAME)

    conn.execute("DELETE FROM detections")

    conn.commit()
    conn.close()

init_db()

# ==========================================
# 7. AI MODEL
# ==========================================

@st.cache_resource
def load_model():

    if os.path.exists("waste_best.pt"):
        return YOLO("waste_best.pt"), True

    return YOLO("yolov8n.pt"), False

try:
    model, special_model = load_model()
    model_error = None

except Exception as e:
    model = None
    special_model = False
    model_error = str(e)

# ==========================================
# 8. WASTE CLASSIFICATION
# ==========================================

def classify(name):

    name = name.lower().strip()
    name = name.replace("_", " ")

    categories = {
        "plastic": [
            "plastic", "plastic bottle",
            "plastic bag", "plastic container"
        ],

        "paper": [
            "paper", "cardboard", "book",
            "newspaper", "paperboard"
        ],

        "glass": [
            "glass", "wine glass",
            "glass bottle", "glass jar"
        ],

        "metal": [
            "metal", "can", "tin can",
            "aluminum", "aluminium",
            "metal can"
        ],

        "organic": [
            "banana", "apple", "orange",
            "carrot", "food", "vegetable",
            "fruit", "organic"
        ]
    }

    for category, words in categories.items():

        if name in words or any(
            name.startswith(word + " ") for word in words
        ):
            return category

    # COCO моделіндегі bottle материалы нақты белгісіз.
    if name == "bottle":
        return "unknown"

    return "other"

# ==========================================
# 9. CATEGORY INFORMATION
# ==========================================

CATEGORY = {
    "kk": {
        "plastic": "Пластик",
        "paper": "Қағаз",
        "glass": "Шыны",
        "metal": "Металл",
        "organic": "Органикалық қалдық",
        "other": "Басқа зат",
        "unknown": "Материалы анықталмаған зат"
    },

    "ru": {
        "plastic": "Пластик",
        "paper": "Бумага",
        "glass": "Стекло",
        "metal": "Металл",
        "organic": "Органические отходы",
        "other": "Другой объект",
        "unknown": "Материал не определен"
    },

    "en": {
        "plastic": "Plastic",
        "paper": "Paper",
        "glass": "Glass",
        "metal": "Metal",
        "organic": "Organic waste",
        "other": "Other object",
        "unknown": "Unknown material"
    }
}

BIN = {
    "plastic": {
        "color": "#F4D03F",
        "emoji": "🟡"
    },

    "paper": {
        "color": "#3985DB",
        "emoji": "🔵"
    },

    "glass": {
        "color": "#239B68",
        "emoji": "🟢"
    },

    "metal": {
        "color": "#89939D",
        "emoji": "⚙️"
    },

    "organic": {
        "color": "#98623D",
        "emoji": "🟤"
    },

    "other": {
        "color": "#888888",
        "emoji": "⚪"
    },

    "unknown": {
        "color": "#888888",
        "emoji": "❔"
    }
}

ADVICE = {
    "kk": {
        "plastic": "Пластикті босатып, жергілікті сұрыптау ережесіне сай қайта өңдеуге жіберіңіз.",
        "paper": "Қағазды құрғақ күйде бөлек жинаңыз.",
        "glass": "Шыныны арнайы қабылдау орнына өткізіңіз.",
        "metal": "Металл қалдықтарын бөлек жинап, қайта өңдеуге жіберіңіз.",
        "organic": "Органикалық қалдықтарды компост жасауға пайдалануға болады.",
        "other": "Заттың материалын анықтап, сұрыптау ережесін тексеріңіз.",
        "unknown": "Заттың нақты материалын тексеріңіз. Бөтелке пластик те, шыны да болуы мүмкін."
    },

    "ru": {
        "plastic": "Сдавайте пластик на переработку согласно местным правилам.",
        "paper": "Собирайте бумагу отдельно и в сухом виде.",
        "glass": "Сдавайте стекло в специальные пункты приема.",
        "metal": "Собирайте металл отдельно для переработки.",
        "organic": "Органические отходы можно использовать для компоста.",
        "other": "Проверьте материал и местные правила сортировки.",
        "unknown": "Проверьте материал. Бутылка может быть пластиковой или стеклянной."
    },

    "en": {
        "plastic": "Recycle plastic according to local rules.",
        "paper": "Collect paper separately and keep it dry.",
        "glass": "Take glass to designated collection points.",
        "metal": "Collect metal separately for recycling.",
        "organic": "Organic waste can be composted.",
        "other": "Check the material and local sorting rules.",
        "unknown": "Check the material. The bottle may be plastic or glass."
    }
}

# ==========================================
# 10. BIN ILLUSTRATION
# ==========================================

def show_bin(category):

    info = BIN[category]

    name = CATEGORY[st.session_state.lang][category]

    advice = ADVICE[st.session_state.lang][category]

    st.markdown(f"""
    <div style="
        background:#F5FAF6;
        border:2px solid {info['color']};
        border-radius:20px;
        padding:22px;
        text-align:center;
        margin:15px 0;
    ">

        <div style="font-size:55px;">
            {info['emoji']}
        </div>

        <div style="
            width:105px;
            height:110px;
            background:{info['color']};
            margin:20px auto;
            border-radius:12px 12px 22px 22px;
            border:3px solid rgba(0,0,0,0.12);
        ">

            <div style="
                height:12px;
                width:120px;
                background:{info['color']};
                margin-left:-8px;
                border-radius:8px;
            "></div>

            <div style="
                color:white;
                font-size:42px;
                padding-top:25px;
            ">
                ♻
            </div>

        </div>

        <h2 style="color:#14532D !important;">
            {name}
        </h2>

        <p style="color:#263B2D !important;">
            {advice}
        </p>

    </div>
    """, unsafe_allow_html=True)

# ==========================================
# 11. HEADER
# ==========================================

st.markdown("""
<div style="
background:linear-gradient(110deg,#14532D,#269653);
padding:30px;
border-radius:20px;
text-align:center;
">

<h1 style="color:white !important;">
🌱 EcoVision AI
</h1>

<p style="color:white !important;font-size:19px;">
Smart Environmental Sorting Platform
</p>

<p style="color:white !important;">
Protect Nature • Reduce Waste • Save Our Planet
</p>

</div>
""", unsafe_allow_html=True)

# ==========================================
# 12. NAVIGATION
# ==========================================

pages = [
    t["home"],
    t["detect"],
    t["stats"],
    t["history"],
    t["challenge"],
    t["tips"],
    t["about"]
]

page = st.sidebar.radio(
    "🌿 MENU",
    pages,
    index=pages.index(st.session_state.page)
    if st.session_state.page in pages else 0
)

st.session_state.page = page

# ==========================================
# 13. HOME
# ==========================================

if page == t["home"]:

    st.header(t["welcome"])

    st.write(t["description"])

    c1, c2, c3 = st.columns(3)

    c1.metric("🤖 AI", "YOLOv8")

    c2.metric("♻️", "5 санат")

    c3.metric("🌍", "Eco Future")

    st.markdown(f"""
    <div class="eco-card">
        <h3>🌍 {t["mission"]}</h3>
        <p>{t["project"]}</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("🌿 EcoVision AI мүмкіндіктері")

    col1, col2 = st.columns(2)

    with col1:

        if st.button(t["detect"], use_container_width=True):
            st.session_state.page = t["detect"]
            st.rerun()

        if st.button(t["stats"], use_container_width=True):
            st.session_state.page = t["stats"]
            st.rerun()

        if st.button(t["history"], use_container_width=True):
            st.session_state.page = t["history"]
            st.rerun()

    with col2:

        if st.button(t["challenge"], use_container_width=True):
            st.session_state.page = t["challenge"]
            st.rerun()

        if st.button(t["tips"], use_container_width=True):
            st.session_state.page = t["tips"]
            st.rerun()

        if st.button(t["about"], use_container_width=True):
            st.session_state.page = t["about"]
            st.rerun()

# ==========================================
# 14. DETECTION
# ==========================================

elif page == t["detect"]:

    st.header(t["detect"])

    st.write(t["upload"])

    uploaded = st.file_uploader(
        "📸 JPG / PNG",
        type=["jpg", "jpeg", "png"],
        key="upload_image"
    )

    st.write(t["camera"])

    camera = st.camera_input(
        "📷 Camera",
        key="camera_image"
    )

    source = camera if camera is not None else uploaded

    if model_error:
        st.error("AI Model Error: " + model_error)

    if source is not None and model is not None:

        image = Image.open(source).convert("RGB")

        st.image(
            image,
            caption="Uploaded Image",
            use_container_width=True
        )

        if st.button(t["analyze"], use_container_width=True):

            with st.spinner("AI суретті талдап жатыр..."):

                results = model.predict(
                    image,
                    conf=0.25
                )

                objects = []

                for result in results:

                    for box in result.boxes:

                        name = model.names[
                            int(box.cls[0])
                        ]

                        confidence = float(box.conf[0]) * 100

                        category = classify(name)

                        objects.append({
                            "name": name,
                            "confidence": confidence,
                            "category": category
                        })

                st.session_state.last_result = objects

                for item in objects:

                    save_detection(
                        item["name"],
                        item["category"],
                        item["confidence"]
                    )

                st.session_state.last_annotated = results[0].plot()

        if st.session_state.last_result:

            st.subheader(t["result"])

            if "last_annotated" in st.session_state:

                st.image(
                    st.session_state.last_annotated,
                    channels="BGR",
                    use_container_width=True
                )

            for item in st.session_state.last_result:

                category = item["category"]

                category_name = CATEGORY[
                    st.session_state.lang
                ][category]

                st.markdown(f"""
                <div class="eco-card">

                    <h3>♻️ {category_name}</h3>

                    <p>
                    <b>{t["object"]}:</b>
                    {category_name}
                    </p>

                    <p>
                    <b>{t["confidence"]}:</b>
                    {item["confidence"]:.1f}%
                    </p>

                    <p>
                    <b>{t["advice"]}:</b>
                    {ADVICE[st.session_state.lang][category]}
                    </p>

                </div>
                """, unsafe_allow_html=True)

                st.progress(
                    min(int(item["confidence"]), 100)
                )

                st.subheader("🗑 " + t["bin"])

                show_bin(category)

            if not st.session_state.last_result:
                st.warning(t["analyze_error"])

    if source is None:
        st.info("Сурет жүктегеннен кейін AI анықтау батырмасын басыңыз.")

# ==========================================
# 15. STATISTICS
# ==========================================

elif page == t["stats"]:

    st.header(t["stats"])

    df = get_history()

    if not df.empty:

        c1, c2, c3 = st.columns(3)

        c1.metric(t["total"], len(df))

        c2.metric(
            t["average"],
            f"{df['confidence'].mean():.1f}%"
        )

        c3.metric(
            "Eco Categories",
            df["category"].nunique()
        )

        st.subheader("📊 Қалдықтар диаграммасы")

        chart = df["category"].value_counts()

        st.bar_chart(chart)

        st.subheader("📈 Санаттар бойынша мәлімет")

        for category, count in chart.items():

            if category in CATEGORY["kk"]:

                st.write(
                    f"♻️ {CATEGORY['kk'][category]}: {count}"
                )

        st.dataframe(
            df,
            use_container_width=True
        )

        st.download_button(
            t["download"],
            df.to_csv(index=False).encode("utf-8-sig"),
            file_name="EcoVision_Statistics.csv",
            mime="text/csv"
        )

    else:

        st.info(t["no_stats"])

        st.markdown("""
        ### Статистика қалай жұмыс істейді?

        1. Қоқыстың суретін жүктеңіз.
        2. AI анықтау батырмасын басыңыз.
        3. Нәтиже автоматты түрде тарихқа жазылады.
        4. Статистика бөліміне өтіңіз.
        5. Диаграмма мен көрсеткіштерді қараңыз.
        """)

# ==========================================
# 16. HISTORY
# ==========================================

elif page == t["history"]:

    st.header(t["history"])

    st.markdown(f"""
    <div class="eco-card">
        <h3>🕘 Анықтау тарихы</h3>
        <p>{t["history_info"]}</p>
    </div>
    """, unsafe_allow_html=True)

    df = get_history()

    if not df.empty:

        st.success(
            f"Барлығы {len(df)} анықтау нәтижесі сақталған."
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("♻️ Соңғы анықтаулар")

        for _, row in df.head(10).iterrows():

            category = row["category"]

            category_name = CATEGORY[
                st.session_state.lang
            ].get(category, category)

            st.markdown(f"""
            <div class="eco-card">
                <h3>♻️ {category_name}</h3>
                <p>Уақыты: {row['date']}</p>
                <p>Сенімділігі: {row['confidence']:.1f}%</p>
            </div>
            """, unsafe_allow_html=True)

        st.download_button(
            t["download"],
            df.to_csv(index=False).encode("utf-8-sig"),
            "EcoVision_History.csv",
            "text/csv"
        )

        if st.button(t["clear"]):

            clear_history()

            st.session_state.last_result = []

            st.success("Тарих тазартылды!")

            st.rerun()

    else:

        st.info(t["empty"])

        st.subheader("📚 Сұрыптау туралы ақпарат")

        information = [
            ("🟡 Пластик", "Пластик бөтелкелер мен пластик қаптамалар."),
            ("🔵 Қағаз", "Қағаз, картон және газет."),
            ("🟢 Шыны", "Шыны бөтелкелер мен шыны ыдыстар."),
            ("⚙️ Металл", "Металл банкалар мен алюминий қалдықтары."),
            ("🟤 Органикалық қалдық", "Жеміс-жидек және көкөніс қалдықтары.")
        ]

        for title, description in information:

            st.markdown(f"""
            <div class="eco-card">
                <h3>{title}</h3>
                <p>{description}</p>
            </div>
            """, unsafe_allow_html=True)

        st.warning(
            "Бұл ақпараттық мысалдар. Нақты анықтау тарихы сурет жүктегеннен кейін толтырылады."
        )

# ==========================================
# 17. ECO CHALLENGE
# ==========================================

elif page == t["challenge"]:

    st.header(t["challenge"])

    tasks = [
        "♻️ Пластикті бөлек жинау",
        "💧 Суды үнемдеу",
        "🌳 Ағаш отырғызу",
        "📄 Қағазды сұрыптау",
        "🛍️ Қайта қолданылатын сөмке пайдалану"
    ]

    st.markdown("""
    <div class="eco-card">
        <h3>🌍 Табиғатты бірге қорғайық!</h3>
        <p>Күнделікті экологиялық тапсырмаларды орындап,
        Eco ұпайларын жинаңыз.</p>
    </div>
    """, unsafe_allow_html=True)

    st.metric(
        t["points"],
        st.session_state.challenge_points
    )

    today = str(datetime.now().date())

    if st.session_state.challenge_date != today:

        st.session_state.challenge_date = today
        st.session_state.completed_tasks = []

    st.subheader(t["task"])

    for i, task in enumerate(tasks):

        completed = i in st.session_state.completed_tasks

        if st.checkbox(
            task,
            value=completed,
            key=f"task_{today}_{i}"
        ):

            if i not in st.session_state.completed_tasks:

                st.session_state.completed_tasks.append(i)

                st.session_state.challenge_points += 10

                st.success(t["success"])

        elif i in st.session_state.completed_tasks:

            st.session_state.completed_tasks.remove(i)

            st.session_state.challenge_points = max(
                0,
                st.session_state.challenge_points - 10
            )

    st.progress(
        len(st.session_state.completed_tasks) / len(tasks)
    )

# ==========================================
# 18. TIPS
# ==========================================

elif page == t["tips"]:

    st.header(t["tips_title"])

    tips = {
        "kk": [
            ("♻️ Пластик", "Пластикті қайта өңдеу орнына өткізіңіз."),
            ("💧 Су", "Суды қажетсіз ағызбаңыз."),
            ("🌳 Табиғат", "Ағаштар мен өсімдіктерді қорғаңыз."),
            ("📄 Қағаз", "Қағазды бөлек жинаңыз."),
            ("🔋 Батарея", "Батареяларды арнайы қабылдау орындарына тапсырыңыз."),
            ("🛍️ Сөмке", "Бір рет қолданылатын пакеттерді азайтыңыз."),
            ("🍃 Органика", "Органикалық қалдықтарды компостқа пайдаланыңыз.")
        ],

        "ru": [
            ("♻️ Пластик", "Сдавайте пластик на переработку."),
            ("💧 Вода", "Не расходуйте воду без необходимости."),
            ("🌳 Природа", "Берегите деревья и растения."),
            ("📄 Бумага", "Собирайте бумагу отдельно."),
            ("🔋 Батарейки", "Сдавайте батарейки в специальные пункты."),
            ("🛍️ Пакеты", "Сократите использование одноразовых пакетов."),
            ("🍃 Органика", "Используйте органические отходы для компоста.")
        ],

        "en": [
            ("♻️ Plastic", "Recycle plastic properly."),
            ("💧 Water", "Avoid wasting water."),
            ("🌳 Nature", "Protect trees and plants."),
            ("📄 Paper", "Collect paper separately."),
            ("🔋 Batteries", "Use designated battery collection points."),
            ("🛍️ Bags", "Reduce single-use plastic bags."),
            ("🍃 Organic", "Compost organic waste.")
        ]
    }

    for title, description in tips[st.session_state.lang]:

        st.markdown(f"""
        <div class="eco-card">
            <h3>{title}</h3>
            <p>{description}</p>
        </div>
        """, unsafe_allow_html=True)

# ==========================================
# 19. ABOUT
# ==========================================

elif page == t["about"]:

    st.header(t["about"])

    st.write(t["project"])

    st.markdown("""
    <div class="eco-card">
        <h3>🎯 Жобаның мақсаты</h3>
        <p>
        Қалдықтарды автоматты түрде анықтау,
        оларды дұрыс сұрыптау және экологиялық
        мәдениетті дамыту.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader(t["technology"])

    technologies = [
        "Python",
        "Streamlit",
        "YOLOv8",
        "Pillow",
        "Pandas",
        "SQLite"
    ]

    for technology in technologies:

        st.success("✔ " + technology)

    st.subheader("🌍 Жобаның артықшылықтары")

    st.write("""
    - Жасанды интеллект арқылы анықтау.
    - Қалдықтарды сұрыптау бойынша ұсыныстар.
    - Экологиялық статистика.
    - Қолдануға ыңғайлы интерфейс.
    - Көптілді қолдау.
    """)

# ==========================================
# 20. FOOTER
# ==========================================

st.divider()

st.markdown("""
<div style="text-align:center;padding:20px;">

<h2 style="color:#14532D !important;">
🌱 EcoVision AI
</h2>

<p>
Таза болашақ үшін бірге!
</p>

<p>
Artificial Intelligence for a Cleaner Future 🌍
</p>

</div>
""", unsafe_allow_html=True)
