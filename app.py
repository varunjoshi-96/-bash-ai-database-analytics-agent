# Imports
import pandas as pd
from pandasql import sqldf
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import gradio as gr

# Load data
df = pd.read_csv("data/transactions.csv")

# SQL tool
def run_sql(query):
    try:
        return sqldf(query, {"df": df})
    except Exception as e:
        return str(e)

# Load schema
with open("docs/schema_and_metrics.md", "r") as f:
    schema_text = f.read()

# Chunking
def chunk_text(text, chunk_size=400):
    paragraphs = text.split("\n")
    chunks = []
    current_chunk = ""

    for para in paragraphs:
        if len(current_chunk) + len(para) <= chunk_size:
            current_chunk += para + "\n"
        else:
            chunks.append(current_chunk.strip())
            current_chunk = para + "\n"

    if current_chunk:
        chunks.append(current_chunk.strip())

    return chunks

chunks = chunk_text(schema_text)

# Embeddings
model = SentenceTransformer("all-MiniLM-L6-v2")
chunk_embeddings = model.encode(chunks, convert_to_numpy=True)

dimension = chunk_embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(chunk_embeddings)

# Retrieval
def retrieve_relevant_chunks(query, top_k=2):
    query_embedding = model.encode([query], convert_to_numpy=True)
    distances, indices = index.search(query_embedding, top_k)
    return [chunks[i] for i in indices[0]]

# SQL planner
def build_sql(question):
    q = question.lower()

    if "revenue" in q and "product" in q:
        return """
        SELECT product, SUM(amount) AS revenue
        FROM df WHERE status='success'
        GROUP BY product ORDER BY revenue DESC
        """

    if "failed" in q and "region" in q:
        return """
        SELECT region, COUNT(*) AS failed_transactions
        FROM df WHERE status='failed'
        GROUP BY region ORDER BY failed_transactions DESC
        """

    return "SELECT COUNT(*) FROM df"

# Agent
def agent_answer(question):
    context = retrieve_relevant_chunks(question)
    sql_query = build_sql(question)
    result = run_sql(sql_query)

    return {
        "sql": sql_query,
        "result": result,
        "context": context
    }

# UI
def chat_with_bot(question):
    response = agent_answer(question)

    return f"""
### SQL
{response['sql']}

### Result
{response['result']}

### Context Used
{response['context']}
"""

demo = gr.Interface(
    fn=chat_with_bot,
    inputs="text",
    outputs="markdown",
    title="AI Database Analytics Bot"
)

if __name__ == "__main__":
    demo.launch()