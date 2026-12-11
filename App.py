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
import os
# ==========================================
# 1. PAGE SETTINGS
# ==========================================
st.set_page_config(
    page_title="EcoVision AI",
    page_icon="🌱",
    layout="wide"
)
# ==========================================
# 2. TRANSLATIONS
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
        "subtitle": "Ақылды экологиялық сұрыптау платформасы",
        "description": "Жасанды интеллект көмегімен қалдықтарды анықтап, дұрыс сұрыптаңыз.",
        "upload": "Қоқыстың суретін жүктеңіз",
        "analyze": "🤖 Суретті талдау",
        "result": "AI анықтау нәтижесі",
        "detected": "Анықталған зат",
        "confidence": "Сенімділік",
        "category": "Қалдық санаты",
        "advice": "Экологиялық кеңес",
        "total": "Анықталған заттар",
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
        "bins": "Қоқыс жәшігі",
        "plastic": "Пластик",
        "paper": "Қағаз",
        "glass": "Шыны",
        "metal": "Металл",
        "organic": "Органикалық қалдық",
        "other": "Анықталмаған зат",
        "analyze_error": "Нысан анықталмады. Басқа сурет жүктеп көріңіз.",
        "recommendation": "Қайта өңдеу бойынша ұсыныс",
        "impact": "Экологиялық көрсеткіштер"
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
        "analyze": "🤖 Анализировать изображение",
        "result": "Результат AI",
        "detected": "Обнаруженный объект",
        "confidence": "Уверенность",
        "category": "Категория отходов",
        "advice": "Экологический совет",
        "total": "Обнаружено объектов",
        "average": "Средняя уверенность",
        "download": "📥 Скачать отчет",
        "clear": "🗑 Очистить историю",
        "task": "Задание дня",
        "done": "✅ Выполнено",
        "success": "Отлично! Вы помогли природе!",
        "empty": "Пока нет данных.",
        "mission": "Наша миссия",
        "technologies": "Используемые технологии",
        "footer": "Вместе к чистому будущему!",
        "bins": "Контейнер для отходов",
        "plastic": "Пластик",
        "paper": "Бумага",
        "glass": "Стекло",
        "metal": "Металл",
        "organic": "Органические отходы",
        "other": "Неопределенный объект",
        "analyze_error": "Объект не обнаружен.",
        "recommendation": "Рекомендация по переработке",
        "impact": "Экологические показатели"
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
        "description": "Identify and sort waste using artificial intelligence.",
        "upload": "Upload waste image",
        "analyze": "🤖 Analyze Image",
        "result": "AI Detection Result",
        "detected": "Detected object",
        "confidence": "Confidence",
        "category": "Waste category",
        "advice": "Environmental advice",
        "total": "Detected objects",
        "average": "Average confidence",
        "download": "📥 Download Report",
        "clear": "🗑 Clear History",
        "task": "Today's Challenge",
        "done": "✅ Completed",
        "success": "Great! You helped nature!",
        "empty": "No data available yet.",
        "mission": "Our Mission",
        "technologies": "Technologies Used",
        "footer": "Together for a cleaner future!",
        "bins": "Waste container",
        "plastic": "Plastic",
        "paper": "Paper",
        "glass": "Glass",
        "metal": "Metal",
        "organic": "Organic waste",
        "other": "Unknown object",
        "analyze_error": "No object detected.",
        "recommendation": "Recycling recommendation",
        "impact": "Environmental indicators"
    }
}
# ==========================================
# 3. SESSION STATE
# ==========================================
if "lang" not in st.session_state:
    st.session_state.lang = "kk"
if "page" not in st.session_state:
    st.session_state.page = "🏠 Басты бет"
if "history" not in st.session_state:
    st.session_state.history = []
if "result" not in st.session_state:
    st.session_state.result = None
if "challenge_done" not in st.session_state:
    st.session_state.challenge_done = False
t = TEXT[st.session_state.lang]
# ==========================================
# 4. DESIGN AND FONT
# ==========================================
st.markdown("""
<style>
@import url(
'https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;600;700;800&display=swap'
);
html, body, [class*="css"] {
    font-family: 'Roboto', sans-serif !important;
    color: #173D2B !important;
}
.stApp {
    background: linear-gradient(
        135deg,
        #E8F5E9,
        #F8FFF9,
        #DDF2E2
    );
}
.block-container {
    background: #FFFFFF;
    border-radius: 22px;
    padding: 2rem !important;
    margin-top: 1rem;
    box-shadow: 0 5px 25px rgba(0,0,0,0.09);
}
/* HEADINGS */
h1 {
    color: #14532D !important;
    font-size: 38px !important;
    font-weight: 800 !important;
}
h2 {
    color: #166534 !important;
    font-size: 29px !important;
    font-weight: 700 !important;
}
h3 {
    color: #166534 !important;
    font-size: 22px !important;
}
p, label, li {
    color: #243B2D !important;
    font-size: 17px !important;
    line-height: 1.6 !important;
}
/* SIDEBAR */
[data-testid="stSidebar"] {
    background: #E1F2E5 !important;
}
[data-testid="stSidebar"] * {
    color: #14532D !important;
}
/* ALL BUTTONS */
.stButton > button {
    background: #238B57 !important;
    color: #FFFFFF !important;
    border: 2px solid #238B57 !important;
    border-radius: 13px !important;
    min-height: 52px !important;
    font-size: 17px !important;
    font-weight: 700 !important;
    transition: 0.2s;
}
.stButton > button p,
.stButton > button span,
.stButton > button div {
    color: #FFFFFF !important;
}
.stButton > button:hover {
    background: #14532D !important;
    border-color: #14532D !important;
    color: white !important;
    transform: translateY(-2px);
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
/* CARDS */
.eco-card {
    background: #EAF7ED;
    border: 1px solid #C4E5CC;
    border-left: 7px solid #238B57;
    border-radius: 15px;
    padding: 20px;
    margin: 12px 0;
}
.eco-card h3 {
    color: #14532D !important;
}
.eco-card p {
    color: #243B2D !important;
}
/* METRICS */
[data-testid="stMetric"] {
    background: #EAF7ED;
    padding: 17px;
    border-radius: 15px;
    border: 1px solid #C4E5CC;
}
[data-testid="stMetricValue"] {
    color: #14532D !important;
    font-weight: 800 !important;
}
[data-testid="stMetricLabel"] {
    color: #315C3E !important;
}
/* TABS */
.stTabs [data-baseweb="tab"] {
    color: #14532D !important;
    font-size: 16px !important;
    font-weight: 700 !important;
}
/* DOWNLOAD */
.stDownloadButton > button {
    background: #176B40 !important;
    color: white !important;
}
/* MOBILE */
@media(max-width: 768px) {
    h1 {
        font-size: 28px !important;
    }
    h2 {
        font-size: 23px !important;
    }
    p, label {
        font-size: 16px !important;
    }
    .block-container {
        padding: 1rem !important;
    }
}
</style>
""", unsafe_allow_html=True)
# ==========================================
# 5. HEADER
# ==========================================
st.markdown("""
<div style="
background:linear-gradient(110deg,#14532D,#269653);
padding:25px 15px;
border-radius:20px;
text-align:center;
">
<h1 style="color:white !important;">
🌱 EcoVision AI
</h1>
<p style="color:white !important;font-size:19px !important;">
Smart Environmental Sorting Platform
</p>
<p style="color:white !important;">
Protect Nature • Reduce Waste • Save Our Planet
</p>
</div>
""", unsafe_allow_html=True)
st.write("")
# ==========================================
# 6. LANGUAGE
# ==========================================
languages = {
    "🇰🇿 Қазақша": "kk",
    "🇷🇺 Русский": "ru",
    "🇬🇧 English": "en"
}
selected = st.sidebar.selectbox(
    "🌐 Тілді таңдаңыз / Выберите язык",
    list(languages.keys()),
    index=list(languages.values()).index(
        st.session_state.lang
    )
)
new_lang = languages[selected]
if new_lang != st.session_state.lang:
    st.session_state.lang = new_lang
    st.rerun()
t = TEXT[st.session_state.lang]
# ==========================================
# 7. NAVIGATION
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
if st.session_state.page not in pages:
    st.session_state.page = t["home"]
page = st.sidebar.radio(
    "🌿 NAVIGATION",
    pages,
    index=pages.index(st.session_state.page)
)
st.session_state.page = page
# ==========================================
# 8. MODEL LOADING
# ==========================================
@st.cache_resource
def load_model():
    # Арнайы үйретілген модель болса, соны қолдану
    if os.path.exists("waste_best.pt"):
        return YOLO("waste_best.pt"), "special"
    # Әйтпесе жалпы YOLO моделі
    return YOLO("yolov8n.pt"), "general"
try:
    model, model_type = load_model()
    model_error = None
except Exception as e:
    model = None
    model_type = None
    model_error = str(e)
# ==========================================
# 9. WASTE CLASSIFICATION
# ==========================================
def classify_waste(name):
    name = name.lower().replace("_", " ").strip()
    plastic_words = [
        "plastic", "bottle", "plastic bottle"
    ]
    paper_words = [
        "paper", "cardboard", "book", "newspaper",
        "carton", "paperboard"
    ]
    glass_words = [
        "glass", "wine glass", "glass bottle"
    ]
    metal_words = [
        "metal", "can", "aluminium", "aluminum",
        "tin", "steel", "iron"
    ]
    organic_words = [
        "banana", "apple", "orange", "carrot",
        "food", "organic", "vegetable", "fruit"
    ]
    if any(x in name for x in plastic_words):
        return "plastic"
    if any(x in name for x in paper_words):
        return "paper"
    if any(x in name for x in glass_words):
        return "glass"
    if any(x in name for x in metal_words):
        return "metal"
    if any(x in name for x in organic_words):
        return "organic"
    return "other"
BIN_INFO = {
    "plastic": {
        "color": "#F6D64A",
        "emoji": "🟡",
        "icon": "♻️"
    },
    "paper": {
        "color": "#3985DB",
        "emoji": "🔵",
        "icon": "📄"
    },
    "glass": {
        "color": "#239B68",
        "emoji": "🟢",
        "icon": "🍾"
    },
    "metal": {
        "color": "#8B929A",
        "emoji": "⚙️",
        "icon": "🥫"
    },
    "organic": {
        "color": "#98623D",
        "emoji": "🟤",
        "icon": "🍃"
    },
    "other": {
        "color": "#777777",
        "emoji": "⚪",
        "icon": "❔"
    }
}
ADVICE = {
    "kk": {
        "plastic": "Пластик бөтелкені босатып, жергілікті қабылдау ережесіне сай сұрыптаңыз.",
        "paper": "Қағазды құрғақ күйде жинап, қайта өңдеуге жіберіңіз.",
        "glass": "Шыныны арнайы қабылдау контейнеріне өткізіңіз.",
        "metal": "Металл қалдықтарын бөлек жинап, қайта өңдеу орнына өткізіңіз.",
        "organic": "Органикалық қалдықтарды бөлек жинап, компост жасауға болады.",
        "other": "Заттың материалын тексеріп, жергілікті сұрыптау ережесін қараңыз."
    },
    "ru": {
        "plastic": "Опустошите пластиковую бутылку и сдайте согласно местным правилам.",
        "paper": "Собирайте бумагу в сухом виде отдельно.",
        "glass": "Сдавайте стекло в специальные контейнеры.",
        "metal": "Собирайте металл отдельно для переработки.",
        "organic": "Органические отходы можно собирать отдельно для компоста.",
        "other": "Проверьте материал и местные правила сортировки."
    },
    "en": {
        "plastic": "Empty the plastic bottle and recycle it according to local rules.",
        "paper": "Collect paper separately and keep it dry.",
        "glass": "Place glass in designated collection containers.",
        "metal": "Collect metal separately for recycling.",
        "organic": "Collect organic waste separately for composting.",
        "other": "Check the material and local recycling rules."
    }
}
CATEGORY_NAMES = {
    "kk": {
        "plastic": "Пластик",
        "paper": "Қағаз",
        "glass": "Шыны",
        "metal": "Металл",
        "organic": "Органикалық қалдық",
        "other": "Анықталмаған қалдық"
    },
    "ru": {
        "plastic": "Пластик",
        "paper": "Бумага",
        "glass": "Стекло",
        "metal": "Металл",
        "organic": "Органические отходы",
        "other": "Неопределенный отход"
    },
    "en": {
        "plastic": "Plastic",
        "paper": "Paper",
        "glass": "Glass",
        "metal": "Metal",
        "organic": "Organic waste",
        "other": "Unknown waste"
    }
}
# ==========================================
# 10. BIN DISPLAY
# ==========================================
def show_bin(category):
    info = BIN_INFO[category]
    name = CATEGORY_NAMES[st.session_state.lang][category]
    advice = ADVICE[st.session_state.lang][category]
    st.markdown(f"""
    <div style="
        background:#F7FBF7;
        border:2px solid {info['color']};
        border-radius:18px;
        padding:20px;
        text-align:center;
        margin:15px 0;
    ">
        <div style="font-size:65px;">
            {info['emoji']}
        </div>
        <div style="
            width:95px;
            height:105px;
            background:{info['color']};
            margin:auto;
            border-radius:12px 12px 22px 22px;
            position:relative;
            border:3px solid rgba(0,0,0,0.12);
        ">
            <div style="
                width:110px;
                height:13px;
                background:{info['color']};
                position:relative;
                top:-10px;
                left:-10px;
                border-radius:8px;
            "></div>
            <div style="
                color:white;
                font-size:35px;
                padding-top:25px;
                font-weight:bold;
            ">
                ♻
            </div>
        </div>
        <h2 style="color:#14532D;">
            {name}
        </h2>
        <p style="color:#263B2C;">
            {advice}
        </p>
    </div>
    """, unsafe_allow_html=True)
# ==========================================
# 11. HOME PAGE
# ==========================================
if page == t["home"]:
    st.header(t["welcome"])
    st.write(t["description"])
    c1, c2, c3 = st.columns(3)
    c1.metric("🤖 AI Technology", "YOLOv8")
    c2.metric("♻️ Categories", "5")
    c3.metric("🌍 Mission", "Eco Future")
    st.markdown(f"""
    <div class="eco-card">
        <h3>🌍 {t["mission"]}</h3>
        <p>{t["description"]}</p>
    </div>
    """, unsafe_allow_html=True)
    st.subheader("🌿 EcoVision AI мүмкіндіктері")
    columns = st.columns(2)
    with columns[0]:
        if st.button(t["detect"], use_container_width=True):
            st.session_state.page = t["detect"]
            st.rerun()
        if st.button(t["stats"], use_container_width=True):
            st.session_state.page = t["stats"]
            st.rerun()
        if st.button(t["history"], use_container_width=True):
            st.session_state.page = t["history"]
            st.rerun()
    with columns[1]:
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
# 12. WASTE DETECTION
# ==========================================
elif page == t["detect"]:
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
            caption="Uploaded image",
            use_container_width=True
        )
        if st.button(t["analyze"], use_container_width=True):
            with st.spinner("AI is analyzing the image..."):
                results = model(image, conf=0.25)
                detected = []
                for result in results:
                    for box in result.boxes:
                        name = model.names[int(box.cls[0])]
                        confidence = float(box.conf[0]) * 100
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
                if detected:
                    for item in detected:
                        st.session_state.history.append({
                            "Уақыты": datetime.now().strftime(
                                "%d.%m.%Y %H:%M"
                            ),
                            "Зат": item["name"],
                            "Санат": CATEGORY_NAMES[
                                st.session_state.lang
                            ][item["category"]],
                            "Сенімділік": round(
                                item["confidence"], 1
                            )
                        })
    if st.session_state.result:
        result = st.session_state.result
        st.subheader(t["result"])
        st.image(
            result["image"],
            caption="AI Detection Result",
            use_container_width=True
        )
        if result["objects"]:
            for item in result["objects"]:
                category = item["category"]
                category_name = CATEGORY_NAMES[
                    st.session_state.lang
                ][category]
                st.markdown(f"""
                <div class="eco-card">
                    <h3>{BIN_INFO[category]['icon']} {category_name}</h3>
                    <p><b>{t["detected"]}:</b> {item["name"]}</p>
                    <p><b>{t["confidence"]}:</b> {item["confidence"]:.1f}%</p>
                    <p><b>{t["advice"]}:</b>
                    {ADVICE[st.session_state.lang][category]}</p>
                </div>
                """, unsafe_allow_html=True)
                st.progress(
                    min(int(item["confidence"]), 100)
                )
                st.subheader("🗑 " + t["bins"])
                show_bin(category)
        else:
            st.warning(t["analyze_error"])
# ==========================================
# 13. STATISTICS
# ==========================================
elif page == t["stats"]:
    st.header(t["impact"])
    if st.session_state.history:
        df = pd.DataFrame(st.session_state.history)
        c1, c2, c3 = st.columns(3)
        c1.metric(t["total"], len(df))
        c2.metric(
            t["average"],
            f"{df['Сенімділік'].mean():.1f}%"
        )
        c3.metric(
            "Eco Activity",
            df["Санат"].nunique()
        )
        st.subheader("📊 Қалдықтар диаграммасы")
        st.bar_chart(
            df["Санат"].value_counts()
        )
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
# 14. HISTORY
# ==========================================
elif page == t["history"]:
    st.header(t["history"])
    if st.session_state.history:
        df = pd.DataFrame(st.session_state.history)
        st.dataframe(
            df,
            use_container_width=True
        )
        if st.button(t["clear"]):
            st.session_state.history = []
            st.session_state.result = None
            st.rerun()
    else:
        st.info(t["empty"])
# ==========================================
# 15. ECO CHALLENGE
# ==========================================
elif page == t["challenge"]:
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
    task = challenges[
        st.session_state.lang
    ][today.toordinal() % 5]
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
# 16. ECO TIPS
# ==========================================
elif page == t["tips"]:
    st.header(t["tips"])
    tips = {
        "kk": [
            "♻️ Пластикті қайта өңдеуге тапсырыңыз.",
            "🌳 Ағаш отырғызыңыз.",
            "💧 Суды үнемдеңіз.",
            "📄 Қағазды бөлек жинаңыз.",
            "🔋 Батареяларды арнайы орынға өткізіңіз.",
            "🛍️ Пакеттерді аз пайдаланыңыз."
        ],
        "ru": [
            "♻️ Сдавайте пластик на переработку.",
            "🌳 Сажайте деревья.",
            "💧 Экономьте воду.",
            "📄 Собирайте бумагу отдельно.",
            "🔋 Сдавайте батарейки в специальные пункты.",
            "🛍️ Используйте меньше пакетов."
        ],
        "en": [
            "♻️ Recycle plastic.",
            "🌳 Plant trees.",
            "💧 Save water.",
            "📄 Collect paper separately.",
            "🔋 Recycle batteries properly.",
            "🛍️ Use fewer plastic bags."
        ]
    }
    for tip in tips[st.session_state.lang]:
        st.markdown(f"""
        <div class="eco-card">
            <p>{tip}</p>
        </div>
        """, unsafe_allow_html=True)
# ==========================================
# 17. ABOUT
# ==========================================
elif page == t["about"]:
    st.header(t["about"])
    st.write("""
    EcoVision AI — қоршаған ортаны қорғауға арналған
    жасанды интеллект платформасы.
    Жүйе суреттерді талдап, нысандарды анықтайды
    және қалдықтарды сұрыптау бойынша ұсыныс береді.
    """)
    st.subheader(t["technologies"])
    for tech in [
        "Python",
        "Streamlit",
        "YOLOv8",
        "Pillow",
        "Pandas"
    ]:
        st.success("✔ " + tech)
    st.info(
        "Жоба мақсаты: экологиялық мәдениетті дамыту "
        "және қалдықтарды сұрыптауды жеңілдету."
    )
# ==========================================
# 18. FOOTER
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
