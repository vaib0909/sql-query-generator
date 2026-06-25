import streamlit as st
import pandas as pd
from groq import Groq
import sqlite3
import tempfile
import os

client = Groq(api_key=st.secrets["GROQ_API_KEY"])

st.set_page_config(page_title="SQL Query Generator", page_icon="🗄️", layout="centered")

st.title("🗄️ SQL Query Generator")
st.caption("Ask questions in plain English — get SQL queries + results instantly.")

mode = st.radio("Choose database:", ["Use sample database", "Upload my own database"], horizontal=True)

db_path = None

if mode == "Use sample database":
    from database import create_database
    create_database()
    db_path = "sample_db/ecommerce.db"
    st.info("Using sample e-commerce database (customers, products, orders)")

else:
    uploaded_db = st.file_uploader("Upload your SQLite database (.db file)", type=["db"])
    if uploaded_db:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".db") as f:
            f.write(uploaded_db.read())
            db_path = f.name
        st.success("Database uploaded successfully!")

def get_schema(path):
    conn = sqlite3.connect(path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    schema = ""
    for (table_name,) in tables:
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = cursor.fetchall()
        cols = ", ".join([f"{col[1]} ({col[2]})" for col in columns])
        schema += f"Table: {table_name}\nColumns: {cols}\n\n"
    conn.close()
    return schema

def run_query(path, sql):
    conn = sqlite3.connect(path)
    cursor = conn.cursor()
    cursor.execute(sql)
    columns = [desc[0] for desc in cursor.description]
    rows = cursor.fetchall()
    conn.close()
    return columns, rows

def generate_sql(question, schema):
    prompt = f"""You are an expert SQL assistant. Given the following SQLite database schema, generate a valid SQL query to answer the user's question.

Database Schema:
{schema}

Rules:
- Return ONLY the raw SQL query. No explanation, no markdown, no backticks.
- Use only the tables and columns that exist in the schema.
- Use proper JOINs where needed.
- Limit results to 20 rows unless the question asks for all.

User Question: {question}

SQL Query:"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        max_tokens=300
    )
    return response.choices[0].message.content.strip()

if db_path:
    schema = get_schema(db_path)

    with st.expander("📋 View Database Schema"):
        st.code(schema, language="sql")

    st.markdown("### Ask your question")
    user_question = st.text_input(
        label="Question",
        placeholder="e.g. Which city has the most customers?",
        label_visibility="collapsed"
    )

    run_btn = st.button("Generate SQL & Run", type="primary")

    if run_btn and user_question:
        with st.spinner("Generating SQL..."):
            try:
                sql = generate_sql(user_question, schema)
                st.markdown("### Generated SQL")
                st.code(sql, language="sql")
                st.markdown("### Query Results")
                try:
                    columns, rows = run_query(db_path, sql)
                    if rows:
                        df = pd.DataFrame(rows, columns=columns)
                        st.dataframe(df, use_container_width=True)
                        st.caption(f"{len(rows)} row(s) returned.")
                    else:
                        st.info("Query ran successfully but returned no results.")
                except Exception as db_err:
                    st.warning(f"SQL generated but failed to run: {db_err}")
            except Exception as e:
                st.error(f"Error: {e}")

    elif run_btn and not user_question:
        st.warning("Please enter a question first.")

    if mode == "Use sample database":
        st.markdown("---")
        st.markdown("**Try these examples:**")
        examples = [
            "Which product has the highest price?",
            "Show all customers from Maharashtra",
            "How many orders were delivered?",
            "List all orders placed by Rahul Sharma",
            "Which category has the most products?",
        ]
        for ex in examples:
            st.markdown(f"- *{ex}*")

else:
    if mode == "Upload my own database":
        st.warning("Please upload a .db file to continue.")