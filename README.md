# 🗄️ SQL Query Generator

An AI-powered app that converts plain English questions into SQL queries and returns results instantly.

## 🔗 Live Demo
[Click here to try the app](https://sql-query-generator-apvqhgcdejwpkheu6jwyyp.streamlit.app/)

## 💡 Features
- Natural language to SQL conversion using LLM
- Runs query on real database and shows results
- Built-in schema viewer
- Sample e-commerce database included

## 🛠️ Tech Stack
- Python
- Streamlit
- Groq API (llama-3.3-70b-versatile)
- SQLite
- LangChain (prompt engineering)

## 🚀 Run Locally

1. Clone the repo
```bash
   git clone https://github.com/vaib0909/sql-query-generator.git
   cd sql-query-generator
```

2. Install dependencies
```bash
   pip install -r requirements.txt
```

3. Add your Groq API key in `.streamlit/secrets.toml`
```toml
   GROQ_API_KEY = "your_groq_api_key_here"
```

4. Run the app
```bash
   streamlit run app.py
```

## 📊 Sample Questions to Try
- Which product has the highest price?
- Show all customers from Maharashtra
- How many orders were delivered?
- List all orders placed by Rahul Sharma