import streamlit as st
import pandas as pd
from groq import Groq
from database import create_database, get_schema, run_query
import os

# --- Setup ---
create_database()

client = Groq(api_key=st.secrets["GROQ_API_KEY"])

# --- Page Config ---
st.set_page_config(page_title="SQL Query Generator", page_icon="🗄️", layout="centered")

st.title("🗄️ SQL Query Generator")
st.caption("Ask questions in plain English — get SQL queries + results instantly.")

# --- Show Schema (collapsible) ---
with st.expander("📋 View Database Schema"):
    schema = get_schema()
    st.code(schema, language="sql")

# --- Input ---
st.markdown("### Ask your question")
user_question = st.text_input(
    label="Question",
    placeholder="e.g. Which city has the most customers?",
    label_visibility="collapsed"
)

run_btn = st.button("Generate SQL & Run", type="primary")

# --- Core Logic ---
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


# --- On Submit ---
if run_btn and user_question:
    with st.spinner("Generating SQL..."):
        try:
            schema = get_schema()
            sql = generate_sql(user_question, schema)

            st.markdown("### Generated SQL")
            st.code(sql, language="sql")

            st.markdown("### Query Results")
            try:
                columns, rows = run_query(sql)
                if rows:
                    df = pd.DataFrame(rows, columns=columns)
                    st.dataframe(df, use_container_width=True)
                    st.caption(f"{len(rows)} row(s) returned.")
                else:
                    st.info("Query ran successfully but returned no results.")
            except Exception as db_err:
                st.warning(f"SQL generated but failed to run: {db_err}")
                st.caption("Try rephrasing your question.")

        except Exception as e:
            st.error(f"Error: {e}")

elif run_btn and not user_question:
    st.warning("Please enter a question first.")

# --- Example Questions ---
st.markdown("---")
st.markdown("**Try these examples:**")
examples = [
    "Show all customers from Maharashtra",
    "Which product has the highest price?",
    "How many orders were delivered?",
    "List all orders placed by Rahul Sharma",
    "Which category has the most products?",
]
for ex in examples:
    st.markdown(f"- *{ex}*")