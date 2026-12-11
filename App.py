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
import json
# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="EcoVision AI",
    page_icon="🌱",
    layout="wide"
)
# ==========================================
# MULTILINGUAL SYSTEM
# ==========================================
LANGUAGES = {
    "🇰🇿 Қазақша": "kk",
    "🇷🇺 Русский": "ru",
    "🇬🇧 English": "en"
}
if "language" not in st.session_state:
    st.session_state.language = "kk"
translations = {
    "kk": {
        "title": "EcoVision AI",
        "subtitle": "Ақылды экологиялық сұрыптау платформасы",
        "home": "🏠 Басты бет",
        "detect": "♻️ Қоқысты анықтау",
        "stats": "📊 Статистика",
        "history": "🕘 Тарих",
        "challenge": "🏆 Eco Challenge",
        "tips": "💡 Кеңестер",
        "about": "ℹ️ Жоба туралы",
        "welcome": "Қош келдіңіз!",
        "description": "Жасанды интеллект көмегімен қалдықтарды анықтап, дұрыс сұрыптаңыз.",
        "upload": "📸 Қоқыстың суретін жүктеңіз",
        "analyze": "🤖 Суретті талдау",
        "result": "🔍 AI нәтижесі",
        "detected": "Анықталған нысан",
        "confidence": "AI сенімділігі",
        "category": "Қалдық санаты",
        "advice": "Экологиялық кеңес",
        "no_detection": "Нысан анықталмады. Басқа сурет жүктеңіз.",
        "total": "Анықталған нысандар",
        "average": "Орташа сенімділік",
        "categories": "Қалдық санаттары",
        "download": "📥 Есепті жүктеу",
        "clear": "🗑 Тарихты тазалау",
        "task": "Бүгінгі экологиялық тапсырма",
        "done": "✅ Тапсырманы орындадым",
        "success": "Жарайсыз! Табиғатқа пайдалы қадам жасадыңыз!",
        "mission": "Біздің миссиямыз",
        "tech": "Қолданылған технологиялар",
        "footer": "Таза болашақ үшін бірге!",
        "plastic": "Пластик",
        "paper": "Қағаз",
        "glass": "Шыны",
        "organic": "Органикалық қалдық",
        "other": "Басқа нысан",
        "plastic_advice": "Бөтелкені босатып, жергілікті ережелерге сай пластикті қайта өңдеуге жіберіңіз.",
        "paper_advice": "Қағазды құрғақ күйде бөлек жинаңыз.",
        "glass_advice": "Шыныны арнайы қабылдау орнына өткізіңіз.",
        "organic_advice": "Органикалық қалдықтарды бөлек жинаңыз.",
        "other_advice": "Материалын тексеріп, жергілікті сұрыптау ережесін қараңыз.",
        "eco_impact": "🌍 Экологиялық көрсеткіштер",
        "challenge_info": "Табиғатты қорғауға арналған күнделікті тапсырмалар!",
        "language": "🌐 Тілді таңдаңыз",
        "statistics_empty": "Статистика әзірге бос. Алдымен сурет анықтаңыз.",
        "history_empty": "Анықтау тарихы әзірге бос.",
        "objects_chart": "Қалдықтар диаграммасы",
        "project_text": "EcoVision AI — жасанды интеллект көмегімен қалдықтарды анықтап, оларды дұрыс сұрыптауға көмектесетін экологиялық платформа."
    },
    "ru": {
        "title": "EcoVision AI",
        "subtitle": "Умная экологическая платформа сортировки",
        "home": "🏠 Главная",
        "detect": "♻️ Определение отходов",
        "stats": "📊 Статистика",
        "history": "🕘 История",
        "challenge": "🏆 Eco Challenge",
        "tips": "💡 Советы",
        "about": "ℹ️ О проекте",
        "welcome": "Добро пожаловать!",
        "description": "Определяйте отходы и сортируйте их правильно с помощью искусственного интеллекта.",
        "upload": "📸 Загрузите изображение отходов",
        "analyze": "🤖 Анализировать изображение",
        "result": "🔍 Результат AI",
        "detected": "Обнаруженный объект",
        "confidence": "Точность AI",
        "category": "Категория отходов",
        "advice": "Экологический совет",
        "no_detection": "Объект не обнаружен. Попробуйте другое изображение.",
        "total": "Обнаружено объектов",
        "average": "Средняя уверенность",
        "categories": "Категории отходов",
        "download": "📥 Скачать отчет",
        "clear": "🗑 Очистить историю",
        "task": "Экологическое задание дня",
        "done": "✅ Я выполнил задание",
        "success": "Отлично! Вы сделали полезный шаг для природы!",
        "mission": "Наша миссия",
        "tech": "Используемые технологии",
        "footer": "Вместе к чистому будущему!",
        "plastic": "Пластик",
        "paper": "Бумага",
        "glass": "Стекло",
        "organic": "Органические отходы",
        "other": "Другой объект",
        "plastic_advice": "Опустошите бутылку и сдайте пластик на переработку согласно местным правилам.",
        "paper_advice": "Собирайте бумагу отдельно и в сухом виде.",
        "glass_advice": "Сдавайте стекло в специальные пункты приема.",
        "organic_advice": "Собирайте органические отходы отдельно.",
        "other_advice": "Проверьте материал и местные правила сортировки.",
        "eco_impact": "🌍 Экологические показатели",
        "challenge_info": "Ежедневные задания для защиты природы!",
        "language": "🌐 Выберите язык",
        "statistics_empty": "Статистика пока пуста. Сначала загрузите изображение.",
        "history_empty": "История пока пуста.",
        "objects_chart": "Диаграмма отходов",
        "project_text": "EcoVision AI — экологическая платформа, которая помогает определять отходы и правильно сортировать их с помощью искусственного интеллекта."
    },
    "en": {
        "title": "EcoVision AI",
        "subtitle": "Smart Environmental Sorting Platform",
        "home": "🏠 Home",
        "detect": "♻️ Waste Detection",
        "stats": "📊 Statistics",
        "history": "🕘 History",
        "challenge": "🏆 Eco Challenge",
        "tips": "💡 Tips",
        "about": "ℹ️ About Project",
        "welcome": "Welcome!",
        "description": "Identify and sort waste correctly using artificial intelligence.",
        "upload": "📸 Upload waste image",
        "analyze": "🤖 Analyze Image",
        "result": "🔍 AI Result",
        "detected": "Detected object",
        "confidence": "AI Confidence",
        "category": "Waste category",
        "advice": "Environmental advice",
        "no_detection": "No object detected. Try another image.",
        "total": "Detected objects",
        "average": "Average confidence",
        "categories": "Waste categories",
        "download": "📥 Download Report",
        "clear": "🗑 Clear History",
        "task": "Today's Eco Challenge",
        "done": "✅ I completed the task",
        "success": "Great! You made a positive step for nature!",
        "mission": "Our Mission",
        "tech": "Technologies Used",
        "footer": "Together for a cleaner future!",
        "plastic": "Plastic",
        "paper": "Paper",
        "glass": "Glass",
        "organic": "Organic Waste",
        "other": "Other Object",
        "plastic_advice": "Empty the bottle and recycle plastic according to local rules.",
        "paper_advice": "Collect paper separately and keep it dry.",
        "glass_advice": "Take glass to designated collection points.",
        "organic_advice": "Collect organic waste separately.",
        "other_advice": "Check the material and local sorting rules.",
        "eco_impact": "🌍 Environmental Indicators",
        "challenge_info": "Daily challenges to protect nature!",
        "language": "🌐 Choose Language",
        "statistics_empty": "No statistics yet. Upload an image first.",
        "history_empty": "No detection history yet.",
        "objects_chart": "Waste Chart",
        "project_text": "EcoVision AI is an environmental platform that uses artificial intelligence to identify and sort waste correctly."
    }
}
# Language selection
selected_language = st.sidebar.selectbox(
    "🌐 Language / Тіл / Язык",
    list(LANGUAGES.keys()),
    index=list(LANGUAGES.values()).index(
        st.session_state.language
    )
)
st.session_state.language = LANGUAGES[selected_language]
lang = st.session_state.language
t = translations[lang]
# ==========================================
# DESIGN
# ==========================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700;800&display=swap');
html, body, [class*="css"] {
    font-family: 'Roboto', sans-serif !important;
    color: #173D2B !important;
}
.stApp {
    background: linear-gradient(135deg,#E2F3E6,#F7FFF8,#D8EFDE);
}
.block-container {
    background: white;
    border-radius: 20px;
    padding: 2.2rem !important;
    margin-top: 1.5rem;
    box-shadow: 0 5px 25px rgba(0,0,0,0.10);
}
h1 {
    color: #14532D !important;
    font-size: 40px !important;
    font-weight: 800 !important;
}
h2 {
    color: #166534 !important;
    font-size: 29px !important;
}
h3 {
    color: #166534 !important;
    font-size: 22px !important;
}
p, label, li, span, div {
    font-size: 16px;
}
.stMarkdown p {
    color: #243B2D !important;
    line-height: 1.65;
}
.stButton > button {
    background-color: #198754 !important;
    color: white !important;
    border-radius: 12px !important;
    border: none !important;
    font-weight: 700 !important;
    min-height: 45px;
}
.stButton > button p {
    color: white !important;
}
.stButton > button:hover {
    background-color: #126B40 !important;
}
.eco-card {
    background: #EAF7ED;
    border-left: 6px solid #198754;
    border-radius: 14px;
    padding: 20px;
    margin: 12px 0;
}
.eco-card h3 {
    color: #14532D !important;
}
.eco-card p {
    color: #263B2C !important;
}
[data-testid="stMetric"] {
    background: #EAF7ED;
    padding: 15px;
    border-radius: 14px;
    border: 1px solid #B8DEC3;
}
[data-testid="stMetricValue"] {
    color: #14532D !important;
    font-weight: 800 !important;
}
[data-testid="stSidebar"] {
    background-color: #DDF1E2;
}
[data-testid="stFileUploader"] {
    background: #F0F9F2;
    border-radius: 12px;
    padding: 15px;
}
</style>
""", unsafe_allow_html=True)
# ==========================================
# SESSION DATA
# ==========================================
if "history" not in st.session_state:
    st.session_state.history = []
if "challenge_done" not in st.session_state:
    st.session_state.challenge_done = False
# ==========================================
# AI MODEL
# ==========================================
@st.cache_resource
def load_model():
    return YOLO("yolov8n.pt")
@st.cache_resource
def get_model():
    return load_model()
try:
    model = get_model()
    model_error = None
except Exception as e:
    model = None
    model_error = str(e)
# ==========================================
# WASTE CLASSIFICATION
# ==========================================
def classify_waste(obj):
    obj = obj.lower()
    if obj == "bottle":
        return t["plastic"], "🟡", t["plastic_advice"]
    elif obj == "book":
        return t["paper"], "🔵", t["paper_advice"]
    elif obj == "wine glass":
        return t["glass"], "🟢", t["glass_advice"]
    elif obj in ["banana", "apple", "orange", "carrot"]:
        return t["organic"], "🟢", t["organic_advice"]
    else:
        return t["other"], "⚪", t["other_advice"]
# ==========================================
# HEADER
# ==========================================
st.markdown(f"""
<div style="
background:linear-gradient(90deg,#14532D,#269653);
padding:30px;
border-radius:20px;
text-align:center;
">
<h1 style="color:white !important;">
🌱 {t["title"]}
</h1>
<p style="color:white !important;font-size:20px !important;">
{t["subtitle"]}
</p>
<p style="color:white !important;">
Protect Nature • Reduce Waste • Save Our Planet
</p>
</div>
""", unsafe_allow_html=True)
# ==========================================
# NAVIGATION
# ==========================================
menu = st.sidebar.radio(
    "🌿 MENU",
    [
        t["home"],
        t["detect"],
        t["stats"],
        t["history"],
        t["challenge"],
        t["tips"],
        t["about"]
    ]
)
# ==========================================
# HOME
# ==========================================
if menu == t["home"]:
    st.header(t["welcome"])
    st.write(t["description"])
    col1, col2, col3 = st.columns(3)
    col1.metric("🤖 AI", "YOLOv8")
    col2.metric("♻️", "Eco Sorting")
    col3.metric("🌱", "Green Future")
    st.markdown(f"""
    <div class="eco-card">
    <h3>🌍 {t["mission"]}</h3>
    <p>{t["project_text"]}</p>
    </div>
    """, unsafe_allow_html=True)
    st.subheader("🌿 EcoVision AI")
    c1, c2 = st.columns(2)
    with c1:
        st.info("♻️ " + t["detect"])
        st.info("📊 " + t["stats"])
    with c2:
        st.info("🏆 " + t["challenge"])
        st.info("💡 " + t["tips"])
# ==========================================
# WASTE DETECTION
# ==========================================
elif menu == t["detect"]:
    st.header(t["detect"])
    uploaded_file = st.file_uploader(
        t["upload"],
        type=["jpg", "jpeg", "png"]
    )
    if model_error:
        st.error("AI model error: " + model_error)
    elif uploaded_file:
        image = Image.open(uploaded_file).convert("RGB")
        st.image(
            image,
            caption="Uploaded Image",
            use_container_width=True
        )
        if st.button(t["analyze"]):
            with st.spinner("AI is analyzing..."):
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
            st.subheader(t["result"])
            st.image(
                results[0].plot(),
                caption="AI Detection",
                use_container_width=True
            )
            if detected:
                for item in detected:
                    obj = item["name"]
                    confidence = item["confidence"]
                    category, icon, advice = classify_waste(obj)
                    st.markdown(f"""
                    <div class="eco-card">
                    <h3>{icon} {category}</h3>
                    <p><b>{t["detected"]}:</b> {obj}</p>
                    <p><b>{t["confidence"]}:</b> {confidence:.1f}%</p>
                    <p><b>{t["advice"]}:</b> {advice}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    st.progress(min(int(confidence),100))
                    st.session_state.history.append({
                        "Time": datetime.now().strftime(
                            "%d.%m.%Y %H:%M"
                        ),
                        "Object": obj,
                        "Category": category,
                        "Confidence": round(confidence,1)
                    })
            else:
                st.warning(t["no_detection"])
# ==========================================
# STATISTICS
# ==========================================
elif menu == t["stats"]:
    st.header(t["eco_impact"])
    if st.session_state.history:
        df = pd.DataFrame(st.session_state.history)
        c1, c2, c3 = st.columns(3)
        c1.metric(t["total"],len(df))
        c2.metric(
            t["average"],
            f"{df['Confidence'].mean():.1f}%"
        )
        c3.metric(
            t["categories"],
            df["Category"].nunique()
        )
        st.subheader(t["objects_chart"])
        st.bar_chart(df["Category"].value_counts())
        st.subheader(t["history"])
        st.dataframe(df,use_container_width=True)
        csv = df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            t["download"],
            data=csv,
            file_name="EcoVision_Report.csv",
            mime="text/csv"
        )
    else:
        st.info(t["statistics_empty"])
# ==========================================
# HISTORY
# ==========================================
elif menu == t["history"]:
    st.header(t["history"])
    if st.session_state.history:
        df = pd.DataFrame(st.session_state.history)
        st.dataframe(
            df,
            use_container_width=True
        )
        if st.button(t["clear"]):
            st.session_state.history = []
            st.rerun()
    else:
        st.info(t["history_empty"])
# ==========================================
# ECO CHALLENGE
# ==========================================
elif menu == t["challenge"]:
    st.header(t["challenge"])
    st.write(t["challenge_info"])
    challenges = {
        "kk": [
            "♻️ Пластикті бөлек жинаңыз.",
            "💧 Суды үнемдеңіз.",
            "🌳 Ағаш немесе гүл отырғызыңыз.",
            "🛍️ Қайта пайдаланылатын сөмке қолданыңыз.",
            "📄 Қағазды бөлек жинаңыз."
        ],
        "ru": [
            "♻️ Собирайте пластик отдельно.",
            "💧 Экономьте воду.",
            "🌳 Посадите дерево или цветок.",
            "🛍️ Используйте многоразовую сумку.",
            "📄 Собирайте бумагу отдельно."
        ],
        "en": [
            "♻️ Collect plastic separately.",
            "💧 Save water.",
            "🌳 Plant a tree or flower.",
            "🛍️ Use reusable bags.",
            "📄 Collect paper separately."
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
elif menu == t["tips"]:
    st.header(t["tips"])
    tips = {
        "kk": [
            "♻️ Пластикті қайта өңдеуге тапсырыңыз.",
            "🌳 Ағаш отырғызыңыз.",
            "💧 Суды үнемдеңіз.",
            "🛍️ Пакеттерді аз қолданыңыз.",
            "📄 Қағазды бөлек жинаңыз.",
            "🔋 Батареяларды арнайы орындарға өткізіңіз."
        ],
        "ru": [
            "♻️ Сдавайте пластик на переработку.",
            "🌳 Сажайте деревья.",
            "💧 Экономьте воду.",
            "🛍️ Используйте меньше пакетов.",
            "📄 Собирайте бумагу отдельно.",
            "🔋 Сдавайте батарейки в специальные пункты."
        ],
        "en": [
            "♻️ Recycle plastic.",
            "🌳 Plant trees.",
            "💧 Save water.",
            "🛍️ Use fewer plastic bags.",
            "📄 Collect paper separately.",
            "🔋 Take batteries to special collection points."
        ]
    }
    for tip in tips[lang]:
        st.markdown(f"""
        <div class="eco-card">
        <p>{tip}</p>
        </div>
        """, unsafe_allow_html=True)
# ==========================================
# ABOUT PROJECT
# ==========================================
elif menu == t["about"]:
    st.header(t["about"])
    st.write(t["project_text"])
    st.subheader(t["tech"])
    technologies = [
        "Python",
        "Streamlit",
        "YOLOv8",
        "Pillow",
        "Pandas"
    ]
    for tech in technologies:
        st.success("✔ " + tech)
# ==========================================
# FOOTER
# ==========================================
st.divider()
st.markdown(f"""
<div style="text-align:center;padding:20px;">
<h3 style="color:#14532D !important;">
🌱 EcoVision AI
</h3>
<p>{t["footer"]}</p>
<p>Artificial Intelligence for a Cleaner Future 🌍</p>
</div>
""", unsafe_allow_html=True)
