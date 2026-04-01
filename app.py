# ============================================================
# app.py — Simple version (WITHOUT RAG) — DISABLED
# ============================================================

# from fastapi import FastAPI
# from fastapi.staticfiles import StaticFiles
# from fastapi.responses import FileResponse
# from pydantic import BaseModel
# import requests

# app = FastAPI(title="Indian Legal AI")

# app.mount("/static", StaticFiles(directory="static"), name="static")

# class Query(BaseModel):
#     question: str

# @app.get("/")
# def home():
#     return FileResponse("templates/index.html")

# @app.post("/ask")
# def ask(query: Query):
#     try:
#         response = requests.post(
#             "http://localhost:11434/api/generate",
#             json={
#                 "model": "llama3.2:3b",
#                 "prompt": query.question,
#                 "stream": False
#             },
#             timeout=120
#         )
#         data = response.json()
#         return {
#             "answer": data["response"],
#             "status": "ok"
#         }
#     except Exception as e:
#         return {
#             "answer": f"Error: {str(e)}",
#             "status": "error"
#         }

# @app.get("/health")
# def health():
#     return {"status": "running"}

#code with RAG + LAAMA

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import requests
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings

app = FastAPI(title="Indian Legal AI")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Load Vector DB
CHROMA_PATH = "data/chroma_db"
embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
vectordb = Chroma(
    persist_directory=CHROMA_PATH,
    embedding_function=embeddings
)
print("Vector DB loaded!")

# Request model
class Query(BaseModel):
    question: str

# Home route
@app.get("/")
def home():
    return FileResponse("templates/index.html")

# Ask route
@app.post("/ask")
def ask(query: Query):
    try:
        # 🔥 Reduce k for faster performance
        docs = vectordb.similarity_search(query.question, k=2)

        # 🔥 Limit content size
        context = "\n\n".join([
            f"[{doc.metadata['act']}]\n{doc.page_content[:500]}"
            for doc in docs
        ])

        prompt = f"""You are an expert on Indian law.
Use ONLY the legal sections below to answer the question.
Always mention the Act name and section when relevant.
If the answer is not in the sections below, say "I could not find this in the provided legal documents."

Legal sections:
{context}

Question: {query.question}

Answer:"""

        print("Sending request to Ollama...")

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.2:3b",
                "prompt": prompt,
                "stream": False,
                "options": {
                    "num_predict": 200,
                    "temperature": 0.7
                }
            },
            timeout=600
        )

        print("Response received!")

        data = response.json()

        return {
            "answer": data.get("response", "No response from model"),
            "sources": [doc.metadata["act"] for doc in docs],
            "status": "ok"
        }

    except Exception as e:
        return {
            "answer": f"Error: {str(e)}",
            "sources": [],
            "status": "error"
        }

# Health check
@app.get("/health")
def health():
    return {"status": "running"}