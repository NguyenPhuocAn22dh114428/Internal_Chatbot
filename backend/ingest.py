import os
from dotenv import load_dotenv
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma

from pathlib import Path
load_dotenv(Path(__file__).parent.parent / ".env")

def load_all_documents(docs_dir):
    from langchain_community.document_loaders import DirectoryLoader, TextLoader, PyPDFLoader
    documents = []

    # Đọc txt và md
    for pattern in ["**/*.txt", "**/*.md"]:
        loader = DirectoryLoader(
            docs_dir,
            glob=pattern,
            loader_cls=TextLoader,
            loader_kwargs={"encoding": "utf-8"},
            show_progress=True
        )
        documents.extend(loader.load())

    # Đọc PDF
    pdf_loader = DirectoryLoader(
        docs_dir,
        glob="**/*.pdf",
        loader_cls=PyPDFLoader,
        show_progress=True
    )
    documents.extend(pdf_loader.load())

    return documents


def ingest_documents(
    docs_dir: str = None,
    db_dir: str = None
):
    docs_dir = docs_dir or os.getenv("DOCS_DIR", "./docs")
    db_dir   = db_dir   or os.getenv("CHROMA_DB_DIR", "./db")

    # 1. Load tài liệu (txt + md)
    documents = load_all_documents(docs_dir)
    print(f"Loaded {len(documents)} pages")

    # 2. Chia đoạn
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=int(os.getenv("CHUNK_SIZE", 500)),
        chunk_overlap=int(os.getenv("CHUNK_OVERLAP", 50)),
        separators=["\n\n", "\n", ".", " "]
    )
    chunks = splitter.split_documents(documents)
    print(f"Created {len(chunks)} chunks")

    # 3. Embed + lưu
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

    vectordb = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=db_dir
    )
    print(f"Saved to {db_dir}")
    return vectordb


if __name__ == "__main__":
    ingest_documents()  