import os
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma

def get_retriever(db_dir: str = None, k: int = None):
    db_dir = db_dir or os.getenv("CHROMA_DB_DIR", "./db")
    k = k or int(os.getenv("RETRIEVER_K", 4))

    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    vectordb = Chroma(
        persist_directory=db_dir,
        embedding_function=embeddings
    )
    return vectordb.as_retriever(
        search_type="mmr",          # mmr = đa dạng hơn similarity thuần
        search_kwargs={"k": k, "fetch_k": k * 3}
    )