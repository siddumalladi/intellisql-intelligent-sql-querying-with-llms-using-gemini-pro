import streamlit as st
import sqlite3
import os
import re
from google import genai
from dotenv import load_dotenv

# -----------------------------------
# Page Config
# -----------------------------------
st.set_page_config(page_title="🚀 IntelliSQL", layout="wide")

# -----------------------------------
# Custom Styling (Dark Dashboard Look)
# -----------------------------------
st.markdown("""
<style>
    section[data-testid="stSidebar"] {
        background-color: #0e1117;
        width: 260px !important;
    }

    .sidebar-title {
        color: white;
        font-size: 22px;
        font-weight: bold;
        margin-bottom: 20px;
    }

    h1, h2, h3 {
        color: #00ff99;
    }

    .stButton>button {
        background-color: #00ff99;
        color: black;
        font-weight: bold;
    }

    .stButton>button:hover {
        background-color: #00cc7a;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------
# Load Environment Variables
# -----------------------------------
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    st.error("Missing GOOGLE_API_KEY. Please check your .env file.")
    st.stop()

# -----------------------------------
# Gemini Client
# -----------------------------------
client = genai.Client(api_key=api_key)

# -----------------------------------
# Initialize Database
# -----------------------------------
def initialize_database():
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS STUDENTS (
            NAME TEXT,
            CLASS TEXT,
            MARKS INTEGER,
            COMPANY TEXT
        )
    """)
    conn.commit()
    conn.close()

initialize_database()

# -----------------------------------
# Clean SQL (Fix ```sql issue)
# -----------------------------------
def clean_sql(query):
    query = re.sub(r"```sql", "", query, flags=re.IGNORECASE)
    query = re.sub(r"```", "", query)
    return query.strip()

# -----------------------------------
# Safe Query Checker
# -----------------------------------
def is_safe_query(query):
    query_upper = query.upper()
    if not query_upper.startswith("SELECT"):
        return False

    forbidden = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE"]
    return not any(word in query_upper for word in forbidden)

# -----------------------------------
# Execute SQL Query
# -----------------------------------
def execute_query(sql_query):
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()
    cursor.execute(sql_query)
    rows = cursor.fetchall()
    conn.close()
    return rows

# -----------------------------------
# Get Available Gemini Models
# -----------------------------------
available_models = []

try:
    models = client.models.list()
    for m in models:
        if "gemini" in m.name.lower():
            available_models.append(m.name)
except Exception as e:
    st.sidebar.error(f"Error listing models: {e}")

# -----------------------------------
# Sidebar Navigation
# -----------------------------------
with st.sidebar:
    st.markdown('<div class="sidebar-title">Navigation</div>', unsafe_allow_html=True)

    page = st.radio(
        "",
        ["🏠 Home", "ℹ️ About", "🤖 Intelligent Query Assistance"]
    )

    st.markdown("---")
    st.markdown("### ⚙️ Model Settings")

    if available_models:
        selected_model = st.selectbox(
            "Select Gemini Model",
            available_models
        )
    else:
        selected_model = None
        st.warning("No Gemini models found.")

# -----------------------------------
# System Prompt
# -----------------------------------
system_prompt = """
You are an expert in converting English questions to SQL queries.

The SQL database has a table named STUDENTS with columns:
NAME, CLASS, MARKS, COMPANY.

Return ONLY the SQL query.
Do not include explanations.
"""

# -----------------------------------
# Gemini SQL Generator
# -----------------------------------
def get_gemini_response(question, model_name):
    try:
        response = client.models.generate_content(
            model=model_name,
            contents=[
                {
                    "role": "user",
                    "parts": [
                        {"text": system_prompt + "\n\nUser Question:\n" + question}
                    ]
                }
            ]
        )

        raw_sql = response.candidates[0].content.parts[0].text
        return clean_sql(raw_sql)

    except Exception as e:
        return f"Error: {e}"

# -----------------------------------
# PAGE: HOME
# -----------------------------------
if page == "🏠 Home":

    st.title("🚀 Welcome to IntelliSQL!")
    st.subheader("Revolutionizing Database Querying with Advanced LLM Capabilities")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.image("https://cdn-icons-png.flaticon.com/512/4248/4248443.png", width=300)

    with col2:
        st.markdown("""
        ### 🌟 Wide Range of Offerings

        - 💡 Intelligent Query Assistance  
        - 📊 Data Exploration & Insights  
        - ⚡ Efficient Data Retrieval  
        - 🚀 Performance Optimization  
        - 🧠 Syntax Suggestions  
        - 📈 Trend Analysis  
        """)

# -----------------------------------
# PAGE: ABOUT
# -----------------------------------
elif page == "ℹ️ About":

    st.title("About IntelliSQL")

    st.write("""
    IntelliSQL is an AI-powered SQL assistant built using:

    - Streamlit (Frontend)
    - SQLite (Database)
    - Google Gemini API (LLM Engine)

    It converts natural language questions into SQL queries
    and executes them securely.
    """)

# -----------------------------------
# PAGE: QUERY ASSISTANT
# -----------------------------------
elif page == "🤖 Intelligent Query Assistance":

    st.title("🤖 Intelligent Query Assistant")

    user_question = st.text_input("Ask your database question:")

    if st.button("Generate Query"):

        if not user_question:
            st.warning("Please enter a question.")
        elif not selected_model:
            st.error("No Gemini model available.")
        else:
            with st.spinner("Generating SQL query..."):
                sql_query = get_gemini_response(user_question, selected_model)

            st.subheader("Generated SQL:")
            st.code(sql_query)

            if not is_safe_query(sql_query):
                st.error("Only SELECT queries are allowed.")
            else:
                try:
                    result = execute_query(sql_query)

                    if result:
                        st.subheader("Query Result:")
                        st.dataframe(result)
                    else:
                        st.info("Query executed successfully. No rows returned.")

                except Exception as e:
                    st.error(f"SQL Execution Error: {e}")