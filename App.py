
import streamlit as st
from ultralytics import YOLOWorld
from PIL import Image
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="EcoVision AI",
    page_icon="🌱",
    layout="wide"
)

# ==========================================
# TRANSLATIONS
# ==========================================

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
        "description": "Жасанды интеллект арқылы қалдықтарды анықтап, дұрыс сұрыптаңыз.",
        "upload": "Қоқыстың суретін жүктеңіз",
        "analyze": "🤖 Суретті талдау",
        "result": "AI анықтау нәтижесі",
        "detected": "Анықталған зат",
        "confidence": "AI сенімділігі",
        "category": "Қалдық санаты",
        "advice": "Экологиялық кеңес",
        "total": "Анықталған заттар",
        "average": "Орташа сенімділік",
        "empty": "Әзірге мәлімет жоқ.",
        "clear": "Тарихты тазалау",
        "download": "Есепті жүктеу",
        "task": "Бүгінгі экологиялық тапсырма",
        "done": "Орындадым",
        "success": "Жарайсыз! Табиғатқа пайдалы қадам жасадыңыз!",
        "mission": "Біздің миссиямыз",
        "technologies": "Қолданылған технологиялар",
        "footer": "Таза болашақ үшін бірге!",
        "plastic": "Пластик",
        "paper": "Қағаз және картон",
        "glass": "Шыны",
        "metal": "Металл",
        "organic": "Органикалық қалдық",
        "other": "Басқа қалдық",
        "bins": "Қоқыс контейнері",
        "error": "Нысан анықталмады. Басқа сурет жүктеңіз.",
        "impact": "Экологиялық көрсеткіштер",
        "tips_title": "Экологиялық кеңестер"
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
        "description": "Определяйте и сортируйте отходы с помощью искусственного интеллекта.",
        "upload": "Загрузите фотографию отходов",
        "analyze": "🤖 Анализировать изображение",
        "result": "Результат AI",
        "detected": "Обнаруженный объект",
        "confidence": "Уверенность AI",
        "category": "Категория отходов",
        "advice": "Экологический совет",
        "total": "Обнаружено объектов",
        "average": "Средняя уверенность",
        "empty": "Пока нет данных.",
        "clear": "Очистить историю",
        "download": "Скачать отчет",
        "task": "Экологическое задание дня",
        "done": "Выполнено",
        "success": "Отлично! Вы помогли природе!",
        "mission": "Наша миссия",
        "technologies": "Используемые технологии",
        "footer": "Вместе к чистому будущему!",
        "plastic": "Пластик",
        "paper": "Бумага и картон",
        "glass": "Стекло",
        "metal": "Металл",
        "organic": "Органические отходы",
        "other": "Другие отходы",
        "bins": "Контейнер для отходов",
        "error": "Объект не обнаружен. Попробуйте другое фото.",
        "impact": "Экологические показатели",
        "tips_title": "Экологические советы"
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
        "description": "Identify and sort waste using artificial intelligence.",
        "upload": "Upload waste image",
        "analyze": "🤖 Analyze Image",
        "result": "AI Detection Result",
        "detected": "Detected object",
        "confidence": "AI Confidence",
        "category": "Waste category",
        "advice": "Environmental advice",
        "total": "Detected objects",
        "average": "Average confidence",
        "empty": "No data available.",
        "clear": "Clear history",
        "download": "Download report",
        "task": "Today's Eco Challenge",
        "done": "Completed",
        "success": "Great! You helped nature!",
        "mission": "Our Mission",
        "technologies": "Technologies Used",
        "footer": "Together for a cleaner future!",
        "plastic": "Plastic",
        "paper": "Paper and cardboard",
        "glass": "Glass",
        "metal": "Metal",
        "organic": "Organic waste",
        "other": "Other waste",
        "bins": "Waste container",
        "error": "No object detected. Try another image.",
        "impact": "Environmental indicators",
        "tips_title": "Environmental Tips"
    }
}

ADVICE = {
    "kk": {
        "plastic": "Пластикті бөлек жинап, қайта өңдеуге жіберіңіз.",
        "paper": "Қағаз бен картонды құрғақ күйде жинаңыз.",
        "glass": "Шыныны арнайы контейнерге өткізіңіз.",
        "metal": "Металл қалдықтарын бөлек жинап, қайта өңдеуге жіберіңіз.",
        "organic": "Органикалық қалдықтарды компост жасауға пайдалануға болады.",
        "other": "Заттың материалын тексеріп, жергілікті сұрыптау ережесін қараңыз."
    },
    "ru": {
        "plastic": "Собирайте пластик отдельно и отправляйте на переработку.",
        "paper": "Собирайте бумагу и картон отдельно в сухом виде.",
        "glass": "Сдавайте стекло в специальные контейнеры.",
        "metal": "Собирайте металл отдельно для переработки.",
        "organic": "Органические отходы можно использовать для компоста.",
        "other": "Проверьте материал и местные правила сортировки."
    },
    "en": {
        "plastic": "Collect plastic separately for recycling.",
        "paper": "Collect paper and cardboard separately.",
        "glass": "Put glass in designated recycling containers.",
        "metal": "Collect metal separately for recycling.",
        "organic": "Organic waste can be used for composting.",
        "other": "Check the material and local recycling rules."
    }
}

CATEGORY_NAMES = {
    "kk": {
        "plastic": "Пластик",
        "paper": "Қағаз және картон",
        "glass": "Шыны",
        "metal": "Металл",
        "organic": "Органикалық қалдық",
        "other": "Басқа қалдық"
    },
    "ru": {
        "plastic": "Пластик",
        "paper": "Бумага и картон",
        "glass": "Стекло",
        "metal": "Металл",
        "organic": "Органические отходы",
        "other": "Другие отходы"
    },
    "en": {
        "plastic": "Plastic",
        "paper": "Paper and cardboard",
        "glass": "Glass",
        "metal": "Metal",
        "organic": "Organic waste",
        "other": "Other waste"
    }
}

# ==========================================
# DESIGN
# ==========================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(
        135deg,#E8F5E9,#FFFFFF,#DDF2E2
    );
}

.block-container {
    background: white;
    border-radius: 20px;
    padding: 2rem !important;
    margin-top: 1rem;
    box-shadow: 0 5px 25px rgba(0,0,0,0.08);
}

html, body, [class*="css"] {
    color: #17251B !important;
    font-family: Arial, sans-serif;
}

h1, h2, h3, h4 {
    color: #14532D !important;
}

p, label, li, span, div {
    color: #202820;
}

.stMarkdown p {
    color: #202820 !important;
    line-height: 1.6;
}

[data-testid="stSidebar"] {
    background: #E1F2E5;
}

[data-testid="stSidebar"] * {
    color: #17251B !important;
}

.stButton > button {
    background: #238B57 !important;
    color: white !important;
    border-radius: 12px;
    border: none;
    min-height: 48px;
    font-weight: 700;
}

.stButton > button p {
    color: white !important;
}

.stButton > button:hover {
    background: #14532D !important;
}

.stDownloadButton > button {
    background: #176B40 !important;
    color: white !important;
}

.eco-card {
    background: #EAF7ED;
    border: 1px solid #C4E5CC;
    border-left: 6px solid #238B57;
    border-radius: 15px;
    padding: 20px;
    margin: 12px 0;
}

.eco-card h3 {
    color: #14532D !important;
}

.eco-card p {
    color: #202820 !important;
}

[data-testid="stMetric"] {
    background: #EAF7ED;
    padding: 15px;
    border-radius: 14px;
    border: 1px solid #C4E5CC;
}

[data-testid="stMetricValue"] {
    color: #14532D !important;
}

[data-testid="stFileUploader"] {
    background: #F0F9F2;
    border: 2px dashed #69A77C;
    border-radius: 15px;
    padding: 15px;
}

[data-testid="stFileUploader"] * {
    color: #17251B !important;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# SESSION STATE
# ==========================================

if "lang" not in st.session_state:
    st.session_state.lang = "kk"

if "page" not in st.session_state:
    st.session_state.page = "home"

if "history" not in st.session_state:
    st.session_state.history = []

if "challenge_done" not in st.session_state:
    st.session_state.challenge_done = False

if "result" not in st.session_state:
    st.session_state.result = None

lang = st.session_state.lang
t = TEXT[lang]

# ==========================================
# HEADER
# ==========================================

st.markdown("""
<div style="
background:linear-gradient(110deg,#14532D,#269653);
padding:30px;
border-radius:20px;
text-align:center;
">
<h1 style="color:white !important;font-size:38px;">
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
# LANGUAGE
# ==========================================

languages = {
    "🇰🇿 Қазақша": "kk",
    "🇷🇺 Русский": "ru",
    "🇬🇧 English": "en"
}

selected = st.sidebar.selectbox(
    "🌐 Language / Тіл / Язык",
    list(languages.keys()),
    index=list(languages.values()).index(lang)
)

new_lang = languages[selected]

if new_lang != lang:
    st.session_state.lang = new_lang
    st.rerun()

lang = st.session_state.lang
t = TEXT[lang]

# ==========================================
# NAVIGATION
# ==========================================

pages = [
    ("home", t["home"]),
    ("detect", t["detect"]),
    ("stats", t["stats"]),
    ("history", t["history"]),
    ("challenge", t["challenge"]),
    ("tips", t["tips"]),
    ("about", t["about"])
]

page_keys = [x[0] for x in pages]
page_labels = [x[1] for x in pages]

selected_page = st.sidebar.radio(
    "🌿 NAVIGATION",
    page_labels,
    index=page_keys.index(st.session_state.page)
)

st.session_state.page = page_keys[
    page_labels.index(selected_page)
]

page = st.session_state.page

# ==========================================
# AI MODEL
# ==========================================

WASTE_CLASSES = [
    "plastic bottle",
    "plastic bag",
    "plastic cup",
    "plastic container",
    "plastic packaging",
    "plastic wrapper",
    "plastic food container",
    "glass bottle",
    "glass jar",
    "drinking glass",
    "glass cup",
    "paper",
    "cardboard box",
    "cardboard packaging",
    "newspaper",
    "book",
    "paper bag",
    "aluminum can",
    "metal can",
    "tin can",
    "metal food container",
    "metal bottle",
    "banana peel",
    "banana",
    "apple",
    "orange",
    "food waste",
    "vegetable waste",
    "carrot",
    "plastic toy",
    "battery",
    "electronic waste",
    "shoe",
    "clothing",
    "wood",
    "rubber tire"
]

@st.cache_resource
def load_model():
    model = YOLOWorld("yolov8s-world.pt")
    model.set_classes(WASTE_CLASSES)
    return model

try:
    model = load_model()
    model_error = None
except Exception as e:
    model = None
    model_error = str(e)

# ==========================================
# CLASSIFICATION
# ==========================================

def classify_waste(name):

    name = name.lower()

    if any(x in name for x in [
        "plastic", "polyethylene"
    ]):
        return "plastic"

    if any(x in name for x in [
        "paper", "cardboard", "newspaper", "book"
    ]):
        return "paper"

    if any(x in name for x in [
        "glass bottle", "glass jar",
        "drinking glass", "glass cup"
    ]):
        return "glass"

    if any(x in name for x in [
        "aluminum", "aluminium",
        "metal", "tin can"
    ]):
        return "metal"

    if any(x in name for x in [
        "banana", "apple", "orange",
        "food waste", "vegetable",
        "carrot", "banana peel"
    ]):
        return "organic"

    return "other"

# ==========================================
# BIN DISPLAY
# ==========================================

BIN_INFO = {
    "plastic": ("🟡", "#F6D64A"),
    "paper": ("🔵", "#3985DB"),
    "glass": ("🟢", "#239B68"),
    "metal": ("⚙️", "#8B929A"),
    "organic": ("🟤", "#98623D"),
    "other": ("⚪", "#777777")
}

def show_bin(category):

    emoji, color = BIN_INFO[category]

    name = CATEGORY_NAMES[lang][category]
    advice = ADVICE[lang][category]

    st.markdown(f"""
    <div style="
        background:#F7FBF7;
        border:2px solid {color};
        border-radius:18px;
        padding:20px;
        text-align:center;
        margin:15px 0;
    ">
        <div style="font-size:55px;">
            {emoji}
        </div>
        <div style="
            width:100px;
            height:100px;
            background:{color};
            margin:auto;
            border-radius:12px 12px 20px 20px;
            display:flex;
            align-items:center;
            justify-content:center;
            color:white;
            font-size:38px;
        ">
            ♻
        </div>
        <h2 style="color:#14532D !important;">
            {name}
        </h2>
        <p style="color:#202820 !important;">
            {advice}
        </p>
    </div>
    """, unsafe_allow_html=True)

# ==========================================
# HOME
# ==========================================

if page == "home":

    st.header(t["welcome"])
    st.write(t["description"])

    c1, c2, c3 = st.columns(3)

    c1.metric("🤖 AI Technology", "YOLO-World")
    c2.metric("♻️ Waste Categories", "6")
    c3.metric("🌍 Mission", "Eco Future")

    st.markdown(f"""
    <div class="eco-card">
        <h3>🌍 {t["mission"]}</h3>
        <p>{t["description"]}</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("🌿 EcoVision AI")

    columns = st.columns(2)

    for i, (key, label) in enumerate(pages[1:]):
        with columns[i % 2]:
            if st.button(label, use_container_width=True):
                st.session_state.page = key
                st.rerun()

# ==========================================
# WASTE DETECTION
# ==========================================

elif page == "detect":

    st.header(t["detect"])
    st.write(t["upload"])

    uploaded = st.file_uploader(
        "📸 JPG, JPEG, PNG",
        type=["jpg", "jpeg", "png"]
    )

    if model_error:
        st.error("Model loading error: " + model_error)

    elif uploaded:

        image = Image.open(uploaded).convert("RGB")

        st.image(
            image,
            caption=t["upload"],
            use_container_width=True
        )

        if st.button(t["analyze"], use_container_width=True):

            with st.spinner("AI is analyzing..."):

                results = model.predict(
                    image,
                    conf=0.20,
                    verbose=False
                )

                detected = []

                for result in results:

                    for box in result.boxes:

                        name = model.names[
                            int(box.cls[0])
                        ]

                        confidence = float(
                            box.conf[0]
                        ) * 100

                        category = classify_waste(name)

                        detected.append({
                            "name": name,
                            "confidence": confidence,
                            "category": category
                        })

                annotated = results[0].plot()

                st.session_state.result = {
                    "image": annotated,
                    "objects": detected,
                    "timestamp": datetime.now().strftime(
                        "%d.%m.%Y %H:%M"
                    )
                }

                for item in detected:

                    st.session_state.history.append({
                        "Time": datetime.now().strftime(
                            "%d.%m.%Y %H:%M"
                        ),
                        "Object": item["name"],
                        "Category": CATEGORY_NAMES[lang][
                            item["category"]
                        ],
                        "Confidence": round(
                            item["confidence"], 1
                        )
                    })

    if st.session_state.result:

        result = st.session_state.result

        st.subheader(t["result"])

        st.image(
            result["image"],
            caption="AI Detection",
            use_container_width=True
        )

        if result["objects"]:

            for item in result["objects"]:

                category = item["category"]

                st.markdown(f"""
                <div class="eco-card">
                    <h3>♻️ {CATEGORY_NAMES[lang][category]}</h3>
                    <p><b>{t["detected"]}:</b> {item["name"]}</p>
                    <p><b>{t["confidence"]}:</b> {item["confidence"]:.1f}%</p>
                    <p><b>{t["advice"]}:</b>
                    {ADVICE[lang][category]}</p>
                </div>
                """, unsafe_allow_html=True)

                st.progress(
                    min(int(item["confidence"]), 100)
                )

                st.subheader("🗑 " + t["bins"])

                show_bin(category)

        else:
            st.warning(t["error"])

# ==========================================
# STATISTICS
# ==========================================

elif page == "stats":

    st.header(t["impact"])

    if st.session_state.history:

        df = pd.DataFrame(st.session_state.history)

        c1, c2, c3 = st.columns(3)

        c1.metric(t["total"], len(df))

        c2.metric(
            t["average"],
            f"{df['Confidence'].mean():.1f}%"
        )

        c3.metric(
            "Categories",
            df["Category"].nunique()
        )

        st.subheader("📊 Waste Categories")

        st.bar_chart(
            df["Category"].value_counts()
        )

        st.subheader("Detection Details")

        st.dataframe(
            df,
            use_container_width=True
        )

        csv = df.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            t["download"],
            csv,
            "EcoVision_Report.csv",
            "text/csv"
        )

    else:
        st.info(t["empty"])

# ==========================================
# HISTORY
# ==========================================

elif page == "history":

    st.header(t["history"])

    if st.session_state.history:

        df = pd.DataFrame(st.session_state.history)

        st.metric(t["total"], len(df))

        st.dataframe(
            df,
            use_container_width=True
        )

        st.download_button(
            t["download"],
            df.to_csv(index=False).encode("utf-8-sig"),
            "EcoVision_History.csv",
            "text/csv"
        )

        if st.button(t["clear"]):

            st.session_state.history = []
            st.session_state.result = None

            st.rerun()

    else:
        st.info(t["empty"])

# ==========================================
# ECO CHALLENGE
# ==========================================

elif page == "challenge":

    st.header(t["challenge"])

    challenges = {
        "kk": [
            "♻️ Пластикті бөлек жинаңыз.",
            "💧 Суды үнемдеңіз.",
            "🌳 Ағаш отырғызыңыз.",
            "🛍️ Қайта қолданылатын сөмке пайдаланыңыз.",
            "📄 Қағазды сұрыптаңыз."
        ],

        "ru": [
            "♻️ Собирайте пластик отдельно.",
            "💧 Экономьте воду.",
            "🌳 Посадите дерево.",
            "🛍️ Используйте многоразовую сумку.",
            "📄 Сортируйте бумагу."
        ],

        "en": [
            "♻️ Collect plastic separately.",
            "💧 Save water.",
            "🌳 Plant a tree.",
            "🛍️ Use reusable bags.",
            "📄 Sort paper."
        ]
    }

    today = datetime.now().date()

    task = challenges[lang][today.toordinal() % 5]

    st.markdown(f"""
    <div class="eco-card">
        <h2>🌱 {t["task"]}</h2>
        <h3>{task}</h3>
    </div>
    """, unsafe_allow_html=True)

    if st.button(t["done"]):
        st.session_state.challenge_done = True

    if st.session_state.challenge_done:
        st.success(t["success"])

# ==========================================
# ECO TIPS
# ==========================================

elif page == "tips":

    st.header(t["tips_title"])

    tips = {
        "kk": [
            "♻️ Пластикті қайта өңдеуге тапсырыңыз.",
            "🌳 Ағаш отырғызыңыз.",
            "💧 Суды үнемдеңіз.",
            "📄 Қағазды бөлек жинаңыз.",
            "🔋 Батареяларды арнайы орынға өткізіңіз.",
            "🛍️ Пакеттерді аз пайдаланыңыз.",
            "🍃 Органикалық қалдықтарды компостқа пайдаланыңыз."
        ],

        "ru": [
            "♻️ Сдавайте пластик на переработку.",
            "🌳 Сажайте деревья.",
            "💧 Экономьте воду.",
            "📄 Собирайте бумагу отдельно.",
            "🔋 Сдавайте батарейки в специальные пункты.",
            "🛍️ Используйте меньше пакетов.",
            "🍃 Используйте органические отходы для компоста."
        ],

        "en": [
            "♻️ Recycle plastic.",
            "🌳 Plant trees.",
            "💧 Save water.",
            "📄 Collect paper separately.",
            "🔋 Recycle batteries properly.",
            "🛍️ Use fewer plastic bags.",
            "🍃 Compost organic waste."
        ]
    }

    for tip in tips[lang]:

        st.markdown(f"""
        <div class="eco-card">
            <p>🌱 {tip}</p>
        </div>
        """, unsafe_allow_html=True)

# ==========================================
# ABOUT PROJECT
# ==========================================

elif page == "about":

    st.header(t["about"])

    st.markdown(f"""
    <div class="eco-card">
        <h3>🌍 EcoVision AI</h3>
        <p>{t["description"]}</p>
        <p>Платформа использует искусственный интеллект
        для обнаружения объектов на фотографиях
        и рекомендации способов сортировки отходов.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader(t["technologies"])

    technologies = [
        "Python",
        "Streamlit",
        "YOLO-World",
        "Pillow",
        "Pandas"
    ]

    for tech in technologies:
        st.success("✔ " + tech)

    st.subheader("♻️ Waste Categories")

    for category in [
        "plastic", "paper", "glass",
        "metal", "organic", "other"
    ]:

        st.write(
            "• " + CATEGORY_NAMES[lang][category]
        )

    st.info(
        "EcoVision AI — Artificial Intelligence "
        "for a Cleaner Future 🌍"
    )

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(f"""
<div style="text-align:center;padding:20px;">
    <h2 style="color:#14532D !important;">
        🌱 EcoVision AI
    </h2>
    <p>{t["footer"]}</p>
    <p>Artificial Intelligence for a Cleaner Future 🌍</p>
</div>
""", unsafe_allow_html=True)
