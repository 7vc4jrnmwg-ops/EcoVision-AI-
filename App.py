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
from datetime import datetime

# ---------------- НАСТРОЙКАЛАР ----------------

st.set_page_config(
    page_title="EcoVision AI",
    page_icon="♻️",
    layout="wide"
)

DB = "ecovision_history.db"


# ---------------- ДИЗАЙН ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: Manrope, sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #f2faf4, #edf7f0);
}

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
}

[data-testid="stSidebar"] {
    background: #103d2b;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

.hero {
    background: linear-gradient(120deg, #103d2b, #23784e);
    padding: 2rem;
    border-radius: 22px;
    color: white;
}

.hero h1 {
    color: white;
    font-size: 2.5rem;
}

.card {
    background: white;
    border: 1px solid #e1eee4;
    border-radius: 17px;
    padding: 1.1rem;
    margin-bottom: 12px;
}

.card h3 {
    color: #174b33;
}

div.stButton > button,
div.stDownloadButton > button {
    background: #187347;
    color: white !important;
    border: 0;
    border-radius: 11px;
    font-weight: 700;
}

[data-testid="stMetric"] {
    background: white;
    padding: 1rem;
    border-radius: 15px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- ДЕРЕКҚОР ----------------

def init_db():
    with sqlite3.connect(DB) as conn:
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

init_db()


# ---------------- YOLO МОДЕЛІ ----------------

@st.cache_resource
def get_model():
    return YOLO("yolov8n.pt")


# ---------------- ҚАЛДЫҚ КАТЕГОРИЯЛАРЫ ----------------

WASTE = {
    "wine glass": (
        "Шыны",
        "Жасыл жәшік",
        "🍷",
        "Шыны ыдысты босатып, бөлек жинаңыз."
    ),

    "book": (
        "Қағаз",
        "Көк жәшік",
        "📚",
        "Қағазды құрғақ күйде сақтаңыз."
    ),

    "banana": (
        "Органикалық қалдық",
        "Қоңыр жәшік",
        "🍌",
        "Жеміс қалдығын органикалық қалдықтарға салыңыз."
    ),

    "apple": (
        "Органикалық қалдық",
        "Қоңыр жәшік",
        "🍎",
        "Жеміс қалдығын органикалық қалдықтарға салыңыз."
    ),

    "orange": (
        "Органикалық қалдық",
        "Қоңыр жәшік",
        "🍊",
        "Жеміс қалдығын органикалық қалдықтарға салыңыз."
    ),

    "broccoli": (
        "Органикалық қалдық",
        "Қоңыр жәшік",
        "🥦",
        "Көкөніс қалдығын органикалық қалдықтарға салыңыз."
    ),

    "carrot": (
        "Органикалық қалдық",
        "Қоңыр жәшік",
        "🥕",
        "Көкөніс қалдығын органикалық қалдықтарға салыңыз."
    ),

    "sandwich": (
        "Органикалық қалдық",
        "Қоңыр жәшік",
        "🥪",
        "Тағам қалдығын органикалық қалдықтарға салыңыз."
    ),

    "pizza": (
        "Органикалық қалдық",
        "Қоңыр жәшік",
        "🍕",
        "Тағам қалдығын органикалық қалдықтарға салыңыз."
    ),

    "donut": (
        "Органикалық қалдық",
        "Қоңыр жәшік",
        "🍩",
        "Тағам қалдығын органикалық қалдықтарға салыңыз."
    ),

    "cake": (
        "Органикалық қалдық",
        "Қоңыр жәшік",
        "🍰",
        "Тағам қалдығын органикалық қалдықтарға салыңыз."
    )
}


# ---------------- СУРЕТТІ ТАЛДАУ ----------------

def analyze_image(image, threshold):

    model = get_model()

    result = model.predict(
        image,
        conf=threshold,
        verbose=False
    )[0]

    annotated = Image.fromarray(
        result.plot()[:, :, ::-1]
    )

    found = []

    if result.boxes is not None:

        for box in result.boxes:

            class_id = int(box.cls[0].item())

            name = model.names[class_id]

            confidence = float(box.conf[0].item())

            if name in WASTE:

                category, bin_name, emoji, advice = WASTE[name]

                found.append({
                    "name": name,
                    "category": category,
                    "bin": bin_name,
                    "emoji": emoji,
                    "confidence": confidence,
                    "advice": advice
                })

            elif name == "bottle":

                found.append({
                    "name": name,
                    "category": "Бөтелке — материалы белгісіз",
                    "bin": "Материалын тексеріңіз",
                    "emoji": "🧴",
                    "confidence": confidence,
                    "advice": (
                        "Модель бөтелкені таниды, бірақ оның "
                        "пластик немесе шыны екенін ажыратпайды."
                    )
                })

    return found, annotated


# ---------------- ТАРИХҚА САҚТАУ ----------------

def save_history(rows):

    with sqlite3.connect(DB) as conn:

        for item in rows:

            conn.execute("""
                INSERT INTO detections
                (created_at, object_name, category, confidence, advice)
                VALUES (?, ?, ?, ?, ?)
            """, (
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                item["name"],
                item["category"],
                item["confidence"],
                item["advice"]
            ))


# ---------------- БОЙЫНША МӘЗІР ----------------

with st.sidebar:

    st.markdown("## ♻️ EcoVision AI")

    st.caption("Ақылды қалдықтарды сұрыптау")

    page = st.radio(
        "МӘЗІР",
        [
            "Басты бет",
            "Қалдықты анықтау",
            "Тарих",
            "Статистика",
            "Эко кеңестер",
            "Жоба туралы"
        ]
    )

    st.markdown("---")

    st.caption("YOLOv8n • Streamlit")


# ---------------- БАСТЫ БЕТ ----------------

if page == "Басты бет":

    st.markdown("""
    <div class="hero">
        <h1>♻️ EcoVision AI</h1>
        <p>
        Қалдықтарды сурет арқылы анықтап,
        дұрыс сұрыптауға көмектесетін ақылды жүйе.
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="card">
            <h3>📷 Анықтау</h3>
            <p>Сурет арқылы нысанды анықтау.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="card">
            <h3>🗂 Тарих</h3>
            <p>Бұрынғы нәтижелерді сақтау.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="card">
            <h3>🌱 Кеңестер</h3>
            <p>Экология туралы пайдалы ақпарат.</p>
        </div>
        """, unsafe_allow_html=True)

    st.info(
        "Жоба дайын YOLOv8n моделін қолданады. "
        "Модель COCO деректер жиынындағы 80 жалпы нысанды таниды."
    )


# ---------------- ҚАЛДЫҚТЫ АНЫҚТАУ ----------------

elif page == "Қалдықты анықтау":

    st.title("📷 Қалдықты сурет арқылы анықтау")

    file = st.file_uploader(
        "Суретті таңдаңыз",
        type=["jpg", "jpeg", "png"]
    )

    threshold = st.slider(
        "Анықтау шегі",
        0.10,
        0.90,
        0.35,
        0.05
    )

    if file:

        image = Image.open(file).convert("RGB")

        st.image(
            image,
            caption="Жүктелген сурет",
            use_container_width=True
        )

        if st.button(
            "🔍 Суретті талдау",
            type="primary",
            use_container_width=True
        ):

            with st.spinner("Сурет талданып жатыр..."):

                try:

                    rows, marked_image = analyze_image(
                        image,
                        threshold
                    )

                    st.session_state["result_rows"] = rows
                    st.session_state["result_image"] = marked_image
                    st.session_state["result_file"] = file.name

                    save_history(rows)

                except Exception as error:

                    st.error(f"Қате пайда болды: {error}")

        if (
            st.session_state.get("result_file") == file.name
            and "result_image" in st.session_state
        ):

            st.subheader("Модель нәтижесі")

            st.image(
                st.session_state["result_image"],
                use_container_width=True
            )

            rows = st.session_state["result_rows"]

            if not rows:

                st.warning(
                    "Қолдау көрсетілетін қалдық нысандары табылмады."
                )

            else:

                st.success(
                    f"{len(rows)} нысан анықталды."
                )

                for index, item in enumerate(rows, 1):

                    st.markdown(f"""
                    <div class="card">
                        <h3>
                        {item['emoji']} {index}. {item['name'].capitalize()}
                        </h3>

                        <b>Категория:</b> {item['category']}<br>

                        <b>Жәшік:</b> {item['bin']}<br>

                        <b>Сенімділік:</b>
                        {item['confidence'] * 100:.1f}%

                        <p>{item['advice']}</p>
                    </div>
                    """, unsafe_allow_html=True)

    st.caption(
        "Ескерту: модель бөтелкенің пластик немесе шыны екенін "
        "өздігінен ажырата алмайды."
    )


# ---------------- ТАРИХ ----------------

elif page == "Тарих":

    st.title("🗂 Анықтау тарихы")

    with sqlite3.connect(DB) as conn:

        df = pd.read_sql_query(
            "SELECT * FROM detections ORDER BY id DESC",
            conn
        )

    if df.empty:

        st.info("Тарих әзірге бос.")

    else:

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇️ CSV жүктеу",
            df.to_csv(index=False).encode("utf-8-sig"),
            "ecovision_history.csv",
            "text/csv"
        )

        if st.button("Тарихты тазалау"):

            with sqlite3.connect(DB) as conn:
                conn.execute("DELETE FROM detections")

            st.rerun()


# ---------------- СТАТИСТИКА ----------------

elif page == "Статистика":

    st.title("📊 Статистика")

    with sqlite3.connect(DB) as conn:

        df = pd.read_sql_query(
            "SELECT * FROM detections",
            conn
        )

    if df.empty:

        st.info("Алдымен суреттерді талдаңыз.")

    else:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Анықталған нысандар",
            len(df)
        )

        col2.metric(
            "Нысан түрлері",
            df["object_name"].nunique()
        )

        col3.metric(
            "Орташа сенімділік",
            f"{df['confidence'].mean() * 100:.1f}%"
        )

        st.subheader("Категориялар бойынша")

        st.bar_chart(
            df["category"].value_counts()
        )


# ---------------- ЭКО КЕҢЕСТЕР ----------------

elif page == "Эко кеңестер":

    st.title("🌱 Эко кеңестер")

    tips = [
        (
            "♻️ Қалдықты бөлек жинаңыз",
            "Қағаз, шыны және органикалық қалдықтарды бөлек жинаңыз."
        ),
        (
            "📦 Қағазды құрғақ ұстаңыз",
            "Майланған немесе тағаммен ластанған қағазды бөлек тексеріңіз."
        ),
        (
            "🧴 Қаптаманы дайындаңыз",
            "Қайта өңдеуге өткізер алдында ыдысты босатып, жергілікті ережені тексеріңіз."
        ),
        (
            "🔋 Батарейканы бөлек тапсырыңыз",
            "Батарейкаларды кәдімгі қоқысқа тастамаңыз."
        ),
        (
            "🛍️ Бірреттік заттарды азайтыңыз",
            "Қайта қолданылатын сөмке мен бөтелкені таңдаңыз."
        )
    ]

    for title, description in tips:

        st.markdown(f"""
        <div class="card">
            <h3>{title}</h3>
            <p>{description}</p>
        </div>
        """, unsafe_allow_html=True)


# ---------------- ЖОБА ТУРАЛЫ ----------------

elif page == "Жоба туралы":

    st.title("ℹ️ EcoVision AI туралы")

    st.write("""
    EcoVision AI — қалдыққа қатысты нысандарды сурет арқылы
    анықтап, оларды сұрыптау бойынша кеңес беретін оқу жобасы.
    """)

    st.markdown("""
    **Қолданылатын технологиялар:**

    - Python
    - Streamlit
    - YOLOv8n
    - SQLite
    - Pandas

    **Модельдің шектеулері:**

    YOLOv8n COCO деректер жиынындағы 80 жалпы нысанды таниды.
    Ол барлық қалдықты немесе материал құрамын анықтай алмайды.

    Мысалы, бөтелкені танығанымен, оның пластик не шыны екенін
    сенімді түрде айта алмайды.
    """)
