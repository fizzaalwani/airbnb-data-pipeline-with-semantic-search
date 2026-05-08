# import streamlit as st
# import pandas as pd
# import plotly.express as px

# # --- LangChain Imports ---
# from langchain_community.document_loaders import CSVLoader
# from langchain_groq import ChatGroq
# from langchain_community.embeddings import HuggingFaceEmbeddings
# from langchain_community.vectorstores import Chroma

# # --- CONFIG ---
# st.set_page_config(page_title="Airbnb Pro Dashboard", layout="wide")

# # --- LOAD DATA ---
# @st.cache_data
# def load_data():
#     return pd.read_csv("data/clean_airbnb.csv")

# df = load_data()

# # --- TITLE ---
# st.title("🏡 Airbnb Analytics Dashboard")
# st.markdown("Advanced filtering, insights & AI recommendations")

# # =========================
# # 🔍 SIDEBAR FILTERS
# # =========================
# st.sidebar.header("Filters")

# price_range = st.sidebar.slider(
#     "Price Range",
#     int(df["price_per_night"].min()),
#     int(df["price_per_night"].max()),
#     (50, 500)
# )

# rating_range = st.sidebar.slider(
#     "Rating",
#     float(df["ratings"].min()),
#     float(df["ratings"].max()),
#     (3.5, 5.0)
# )

# bedrooms = st.sidebar.multiselect(
#     "Bedrooms",
#     sorted(df["bedroom"].dropna().unique()),
#     default=sorted(df["bedroom"].dropna().unique())
# )

# nights_range = st.sidebar.slider(
#     "Stay Duration",
#     int(df["nights"].min()),
#     int(df["nights"].max()),
#     (1, 10)
# )

# # NEW FILTERS 🔥
# if "location" in df.columns:
#     locations = st.sidebar.multiselect(
#         "Location",
#         df["location"].dropna().unique(),
#         default=df["location"].dropna().unique()
#     )
# else:
#     locations = None

# if "property_type" in df.columns:
#     property_type = st.sidebar.multiselect(
#         "Property Type",
#         df["property_type"].dropna().unique(),
#         default=df["property_type"].dropna().unique()
#     )
# else:
#     property_type = None

# # =========================
# # APPLY FILTERS
# # =========================
# filtered_df = df[
#     (df["price_per_night"].between(*price_range)) &
#     (df["ratings"].between(*rating_range)) &
#     (df["nights"].between(*nights_range)) &
#     (df["bedroom"].isin(bedrooms))
# ].copy()

# if locations is not None:
#     filtered_df = filtered_df[filtered_df["location"].isin(locations)]

# if property_type is not None:
#     filtered_df = filtered_df[filtered_df["property_type"].isin(property_type)]

# # =========================
# # 📊 METRICS
# # =========================
# col1, col2, col3, col4 = st.columns(4)

# col1.metric("Listings", len(filtered_df))
# col2.metric("Avg Price", f"${filtered_df['price_per_night'].mean():.2f}")
# col3.metric("Avg Rating", f"{filtered_df['ratings'].mean():.2f}")
# col4.metric("Avg Nights", f"{filtered_df['nights'].mean():.1f}")

# st.divider()

# # =========================
# # 🏆 BEST DEALS
# # =========================
# st.subheader("🏆 Best Value Listings")

# filtered_df["value_score"] = filtered_df["ratings"] / filtered_df["price_per_night"]

# top_deals = filtered_df.sort_values("value_score", ascending=False).head(10)

# st.dataframe(top_deals, width="stretch")

# # =========================
# # 📊 VISUALIZATIONS (PRO LEVEL)
# # =========================
# col1, col2 = st.columns(2)

# with col1:
#     fig = px.histogram(
#         filtered_df,
#         x="price_per_night",
#         nbins=30,
#         title="Price Distribution"
#     )
#     st.plotly_chart(fig, width="stretch")

# with col2:
#     fig = px.box(
#         filtered_df,
#         y="ratings",
#         title="Ratings Spread"
#     )
#     st.plotly_chart(fig, width="stretch")

# # --- Scatter ---
# st.subheader("Price vs Rating")

# fig = px.scatter(
#     filtered_df,
#     x="price_per_night",
#     y="ratings",
#     size="nights",
#     color="bedroom",
#     hover_data=filtered_df.columns
# )

# st.plotly_chart(fig, width="stretch")

# # --- Heatmap style (if location exists)
# if "location" in df.columns:
#     st.subheader("Avg Price by Location")

#     loc_price = filtered_df.groupby("location")["price_per_night"].mean().reset_index()

#     fig = px.bar(
#         loc_price,
#         x="location",
#         y="price_per_night",
#         title="Average Price per Location"
#     )
#     st.plotly_chart(fig, width="stretch")

# # =========================
# # 📋 DATA TABLE
# # =========================
# st.subheader("All Listings")
# st.dataframe(filtered_df, width="stretch")

# # =========================
# # 🤖 AI CHATBOT (LANGCHAIN)
# # =========================
# st.divider()
# st.subheader("🤖 Ask AI for Recommendations")

# # Load Vector DB once
# @st.cache_resource
# def load_vector_db():
#     loader = CSVLoader(file_path="data/clean_airbnb.csv")
#     docs = loader.load()

#     st.write(len(docs))

#     embeddings = HuggingFaceEmbeddings(
#        model_name="sentence-transformers/all-MiniLM-L6-v2"
#     )

#     if os.path.exists("airbnb_db"):

#         db = Chroma(
#             persist_directory="airbnb_db",
#             embedding_function=embeddings
#         )

#     else:
#         loader = CSVLoader(file_path="data/clean_airbnb.csv")
#         docs = loader.load()

#         db = Chroma.from_documents(
#             docs,
#             embeddings,
#             persist_directory="airbnb_db"
#         )

#     return db

# with st.spinner("Loading AI recommendation engine..."):
#     vector_db = load_vector_db()


# retriever = vector_db.as_retriever(search_kwargs={"k": 5})

# model = ChatGroq(model="openai/gpt-oss-20b")

# # Chat history
# if "chat_history" not in st.session_state:
#     st.session_state.chat_history = []

# user_query = st.text_input("Ask something like: Best Airbnb under $100 for 5 nights")
# if st.button("Ask AI"):

#     with st.spinner("Thinking..."):

#         docs = retriever.invoke(user_query)

#         context = "\n".join(
#             [doc.page_content for doc in docs]
#         )

#         prompt = f"""
#         You are an Airbnb recommendation assistant.

#         Context:
#         {context}

#         User Question:
#         {user_query}

#         Give concise recommendations.
#         """

#         response = model.invoke(prompt)

#         st.session_state.chat_history.append(
#             ("You", user_query)
#         )

#         st.session_state.chat_history.append(
#             ("AI", response.content)
#         )
# # Show chat
# for role, msg in st.session_state.chat_history:
#     if role == "You":
#         st.markdown(f"**🧑 {msg}**")
#     else:
#         st.markdown(f"**🤖 {msg}**")

import streamlit as st
import pandas as pd
import plotly.express as px
import os
from dotenv import load_dotenv

from langchain_community.document_loaders import CSVLoader
from langchain_groq import ChatGroq
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

st.set_page_config(page_title="Airbnb Pro Dashboard", layout="wide")

load_dotenv()

# ─────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────
if "chat_open" not in st.session_state:
    st.session_state.chat_open = False
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ─────────────────────────────────────────────
# GLOBAL STYLES
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
#MainMenu, footer { visibility: hidden; }

/* ── FAB button (the 💬 / ✕ toggle) ── */
div[data-testid="stButton"]:has(button[data-testid="fab-btn"]) button {
    position: fixed !important;
    bottom: 30px !important;
    right: 30px !important;
    width: 62px !important;
    height: 62px !important;
    border-radius: 50% !important;
    font-size: 26px !important;
    padding: 0 !important;
    z-index: 99999 !important;
    background: linear-gradient(135deg, #FF385C, #c0143c) !important;
    border: none !important;
    box-shadow: 0 6px 28px rgba(255,56,92,0.5) !important;
    color: white !important;
    line-height: 1 !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease !important;
}
div[data-testid="stButton"]:has(button[data-testid="fab-btn"]) button:hover {
    transform: scale(1.1) !important;
    box-shadow: 0 8px 36px rgba(255,56,92,0.65) !important;
}

/* ── Chat panel container ── */
.chat-panel {
    position: fixed;
    bottom: 108px;
    right: 30px;
    width: 360px;
    height: 490px;
    background: #ffffff;
    border-radius: 22px;
    box-shadow: 0 20px 70px rgba(0,0,0,0.18);
    z-index: 99998;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    border: 1px solid rgba(0,0,0,0.07);
    animation: panelIn 0.25s cubic-bezier(0.34,1.4,0.64,1);
}
@keyframes panelIn {
    from { opacity:0; transform: scale(0.88) translateY(16px); }
    to   { opacity:1; transform: scale(1)    translateY(0);     }
}

/* Header */
.cp-header {
    background: linear-gradient(135deg, #FF385C, #c0143c);
    padding: 14px 18px;
    display: flex;
    align-items: center;
    gap: 11px;
    flex-shrink: 0;
}
.cp-icon {
    font-size: 20px;
    background: rgba(255,255,255,0.2);
    border-radius: 50%;
    width: 38px; height: 38px;
    display: flex; align-items: center; justify-content: center;
}
.cp-title { color: white; font-weight: 700; font-size: 15px; margin: 0; }
.cp-sub   { color: rgba(255,255,255,0.8); font-size: 11px; margin: 0; }

/* Messages area */
.cp-messages {
    flex: 1;
    overflow-y: auto;
    padding: 14px 13px 8px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    background: #f8f8fb;
    scroll-behavior: smooth;
}
.cp-messages::-webkit-scrollbar { width: 3px; }
.cp-messages::-webkit-scrollbar-thumb { background: #ddd; border-radius: 3px; }

/* Bubble rows */
.brow      { display:flex; align-items:flex-end; gap:7px; }
.brow.user { flex-direction: row-reverse; }
.bavatar {
    width:27px; height:27px; border-radius:50%;
    display:flex; align-items:center; justify-content:center;
    font-size:13px; flex-shrink:0;
}
.bavatar.ai   { background: linear-gradient(135deg,#FF385C,#c0143c); }
.bavatar.user { background: #e4e4f0; }

.bubble {
    max-width: 80%;
    padding: 9px 13px;
    border-radius: 16px;
    font-size: 13px;
    line-height: 1.55;
    word-wrap: break-word;
    white-space: pre-wrap;
}
.bubble.ai {
    background: #fff;
    color: #1a1a1a;
    border-bottom-left-radius: 4px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.07);
}
.bubble.user {
    background: linear-gradient(135deg,#FF385C,#c0143c);
    color: #fff;
    border-bottom-right-radius: 4px;
}

/* Suggestion chips */
.cp-chips {
    padding: 7px 13px 9px;
    display: flex; gap: 6px; flex-wrap: wrap;
    background: #fff;
    border-top: 1px solid #f0f0f0;
    flex-shrink: 0;
}
.chip {
    background: #fff0f3; color: #c0143c;
    border: 1px solid #ffd0da;
    border-radius: 20px;
    padding: 4px 11px;
    font-size: 11.5px;
    cursor: pointer;
    transition: background 0.15s;
    white-space: nowrap;
}
.chip:hover { background: #ffdce4; }

/* ── Override st.chat_input to sit inside the panel ── */
div[data-testid="stChatInputContainer"] {
    position: fixed !important;
    bottom: 108px !important;
    right: 30px !important;
    width: 360px !important;
    background: white !important;
    border-radius: 0 0 22px 22px !important;
    border-top: 1px solid #eee !important;
    padding: 10px !important;
    z-index: 99999 !important;
    box-shadow: 0 20px 70px rgba(0,0,0,0.18) !important;
}
div[data-testid="stChatInputContainer"] textarea {
    font-family: 'DM Sans', sans-serif !important;
    font-size: 13px !important;
    border-radius: 14px !important;
}
div[data-testid="stChatInputContainer"] textarea:focus {
    border-color: #FF385C !important;
    box-shadow: 0 0 0 2px rgba(255,56,92,0.15) !important;
}

/* ── Clear button compact ── */
div[data-testid="stButton"]:has(button[data-testid="clear-btn"]) button {
    position: fixed !important;
    bottom: 565px !important;
    right: 34px !important;
    background: transparent !important;
    color: rgba(255,255,255,0.75) !important;
    border: none !important;
    font-size: 11px !important;
    padding: 2px 6px !important;
    z-index: 99999 !important;
    box-shadow: none !important;
    min-height: unset !important;
}
div[data-testid="stButton"]:has(button[data-testid="clear-btn"]) button:hover {
    color: white !important;
    background: rgba(255,255,255,0.15) !important;
    border-radius: 8px !important;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# LOAD DATA
# ─────────────────────────────────────────────
@st.cache_data
def load_data():
    return pd.read_csv("data/clean_airbnb.csv")

df = load_data()


# ─────────────────────────────────────────────
# LOAD AI
# ─────────────────────────────────────────────
@st.cache_resource
def load_vector_db():
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    if os.path.exists("airbnb_db"):
        db = Chroma(persist_directory="airbnb_db", embedding_function=embeddings)
    else:
        loader = CSVLoader(file_path="data/clean_airbnb.csv")
        docs = loader.load()
        db = Chroma.from_documents(docs, embeddings, persist_directory="airbnb_db")
    return db

with st.spinner("Loading AI engine..."):
    vector_db = load_vector_db()

retriever = vector_db.as_retriever(search_kwargs={"k": 5})
llm = ChatGroq(model="openai/gpt-oss-20b")


# ─────────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────────
st.title("🏡 Airbnb Analytics Dashboard")
st.markdown("Advanced filtering, insights & AI recommendations")

with st.expander("🔍 Filters", expanded=True):
    fc1, fc2, fc3, fc4 = st.columns(4)
    with fc1:
        price_range = st.slider("Price Range",
                                int(df["price_per_night"].min()),
                                int(df["price_per_night"].max()), (50, 500))
    with fc2:
        rating_range = st.slider("Rating",
                                 float(df["ratings"].min()),
                                 float(df["ratings"].max()), (3.5, 5.0))
    with fc3:
        bedrooms = st.multiselect("Bedrooms",
                                  sorted(df["bedroom"].dropna().unique()),
                                  default=sorted(df["bedroom"].dropna().unique()))
    with fc4:
        nights_range = st.slider("Stay Duration",
                                 int(df["nights"].min()),
                                 int(df["nights"].max()), (1, 10))

filtered_df = df[
    (df["price_per_night"].between(*price_range)) &
    (df["ratings"].between(*rating_range)) &
    (df["nights"].between(*nights_range)) &
    (df["bedroom"].isin(bedrooms))
].copy()

if "location" in df.columns:
    locs = df["location"].dropna().unique()
    chosen_locs = st.multiselect("Location", locs, default=locs)
    filtered_df = filtered_df[filtered_df["location"].isin(chosen_locs)]

# Metrics
m1, m2, m3, m4 = st.columns(4)
m1.metric("Listings",   len(filtered_df))
m2.metric("Avg Price",  f"${filtered_df['price_per_night'].mean():.2f}")
m3.metric("Avg Rating", f"{filtered_df['ratings'].mean():.2f}")
m4.metric("Avg Nights", f"{filtered_df['nights'].mean():.1f}")

st.divider()

st.subheader("🏆 Best Value Listings")
filtered_df["value_score"] = filtered_df["ratings"] / filtered_df["price_per_night"]
st.dataframe(filtered_df.sort_values("value_score", ascending=False).head(10),
             use_container_width=True)

c1, c2 = st.columns(2)
with c1:
    fig = px.histogram(filtered_df, x="price_per_night", nbins=30,
                       title="Price Distribution",
                       color_discrete_sequence=["#FF385C"])
    st.plotly_chart(fig, use_container_width=True)
with c2:
    fig = px.box(filtered_df, y="ratings", title="Ratings Spread",
                 color_discrete_sequence=["#FF385C"])
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Price vs Rating")
fig = px.scatter(filtered_df, x="price_per_night", y="ratings",
                 size="nights", color="bedroom",
                 hover_data=filtered_df.columns)
st.plotly_chart(fig, use_container_width=True)

if "location" in df.columns:
    st.subheader("Avg Price by Location")
    loc_df = filtered_df.groupby("location")["price_per_night"].mean().reset_index()
    fig = px.bar(loc_df, x="location", y="price_per_night",
                 color_discrete_sequence=["#FF385C"])
    st.plotly_chart(fig, use_container_width=True)

st.subheader("📋 All Listings")
st.dataframe(filtered_df, use_container_width=True)


# ─────────────────────────────────────────────
# FLOATING CHAT
# ─────────────────────────────────────────────

# FAB toggle button
fab_label = "✕" if st.session_state.chat_open else "💬"
if st.button(fab_label, key="fab-btn"):
    st.session_state.chat_open = not st.session_state.chat_open
    st.rerun()

if st.session_state.chat_open:

    # Build message bubbles HTML
    welcome_html = """
        <div class="brow">
          <div class="bavatar ai">🏡</div>
          <div class="bubble ai">Hi! I'm your Airbnb assistant 🏡<br>Ask me about listings, prices, or deals!</div>
        </div>"""

    history_html = ""
    for role, text in st.session_state.chat_history:
        safe_text = text.replace("<", "&lt;").replace(">", "&gt;")
        if role == "user":
            history_html += f"""
        <div class="brow user">
          <div class="bavatar user">🧑</div>
          <div class="bubble user">{safe_text}</div>
        </div>"""
        else:
            history_html += f"""
        <div class="brow">
          <div class="bavatar ai">🏡</div>
          <div class="bubble ai">{safe_text}</div>
        </div>"""

    st.markdown(f"""
    <div class="chat-panel">
      <div class="cp-header">
        <div class="cp-icon">🏡</div>
        <div>
          <p class="cp-title">Airbnb Assistant</p>
          <p class="cp-sub">● Online · AI powered</p>
        </div>
      </div>

      <div class="cp-messages" id="msgScroll">
        {welcome_html}
        {history_html}
      </div>

      <div class="cp-chips">
        <span class="chip">Under $100</span>
        <span class="chip">Top rated</span>
        <span class="chip">2 bedrooms</span>
        <span class="chip">Best 5-night deal</span>
      </div>
    </div>

    <script>
      // scroll messages to bottom
      const el = document.getElementById('msgScroll');
      if(el) {{ el.scrollTop = el.scrollHeight; }}
    </script>
    """, unsafe_allow_html=True)

    # Clear button (sits in the header area via CSS)
    if st.session_state.chat_history:
        if st.button("🗑️ clear", key="clear-btn"):
            st.session_state.chat_history = []
            st.rerun()

    # The actual working chat input
    user_query = st.chat_input("Ask about listings...", key="chat_input_widget")

    if user_query:
        st.session_state.chat_history.append(("user", user_query))

        with st.spinner("Thinking..."):
            docs      = retriever.invoke(user_query)
            context   = "\n".join([doc.page_content for doc in docs])
            prompt    = f"""You are a helpful Airbnb recommendation assistant.

Listings data context:
{context}

User question: {user_query}

Reply in a friendly, concise way (max 80 words). Mention specific prices and ratings."""
            response  = llm.invoke(prompt)
            ai_reply  = response.content

        st.session_state.chat_history.append(("ai", ai_reply))
        st.rerun()