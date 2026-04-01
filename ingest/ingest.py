import os
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings

# --- Config ---
PDF_FOLDER  = "data/raw"
CHROMA_PATH = "data/chroma_db"

PDF_NAMES = {
    "bns.pdf":          "BNS 2023",
    "bnss.pdf":         "BNSS 2023",
    "bsa.pdf":          "BSA 2023",
    "constitution.pdf": "Constitution"
}

def extract_text(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

def ingest():
    print("Starting ingestion...")

    all_texts    = []
    all_metadata = []

    for filename, act_name in PDF_NAMES.items():
        path = os.path.join(PDF_FOLDER, filename)
        if not os.path.exists(path):
            print(f"WARNING: {filename} not found, skipping.")
            continue

        print(f"Reading {act_name}...")
        text   = extract_text(path)

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", "Section", ".", " "]
        )
        chunks = splitter.split_text(text)
        print(f"  {act_name} → {len(chunks)} chunks")

        for chunk in chunks:
            all_texts.append(chunk)
            all_metadata.append({
                "act":    act_name,
                "source": filename
            })

    print(f"\nTotal chunks: {len(all_texts)}")
    print("Creating embeddings... this takes 2-5 minutes...")

    embeddings = SentenceTransformerEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    vectordb = Chroma.from_texts(
        texts=all_texts,
        metadatas=all_metadata,
        embedding=embeddings,
        persist_directory=CHROMA_PATH
    )

    vectordb.persist()
    print("\nDone! Vector DB saved to data/chroma_db/")
    print("You can now run: uvicorn app:app --reload")

if __name__ == "__main__":
    ingest()