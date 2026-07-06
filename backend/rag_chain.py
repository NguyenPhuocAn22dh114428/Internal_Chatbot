import os
from pathlib import Path
from unittest import result
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_huggingface import HuggingFaceEmbeddings
from streamlit import context

load_dotenv(Path(__file__).parent.parent / ".env")

SYSTEM_PROMPT = """Bạn là trợ lý nội bộ của công ty. Hãy trả lời dựa HOÀN TOÀN
vào tài liệu được cung cấp dưới đây. Nếu không tìm thấy thông tin,
hãy nói "Tôi không tìm thấy thông tin này trong tài liệu nội bộ."

Quy tắc định dạng:
- Dùng **in đậm** cho thông tin quan trọng (số liệu, tên quy trình)
- Dùng danh sách gạch đầu dòng khi liệt kê nhiều mục
- Dùng tiêu đề ## khi câu trả lời có nhiều phần rõ ràng
- Câu trả lời ngắn gọn thì không cần dùng markdown
- KHÔNG dùng markdown khi câu trả lời chỉ 1-2 câu

Tài liệu tham khảo:
{context}

Câu hỏi: {question}

Trả lời bằng tiếng Việt:"""

def build_chain(db_dir: str = None):
    db_dir = db_dir or os.getenv("CHROMA_DB_DIR", "./db")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )
    vectordb = Chroma(persist_directory=db_dir, embedding_function=embeddings)
    retriever = vectordb.as_retriever(
        search_type="similarity",
        search_kwargs={"k": int(os.getenv("RETRIEVER_K", 4))}
    )

    llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.1, max_tokens=1024)
    prompt = PromptTemplate(template=SYSTEM_PROMPT, input_variables=["context", "question"])

    def answer_question(query: str):
        docs = retriever.invoke(query)
        context = "\n\n".join(doc.page_content for doc in docs)

        chain = prompt | llm
        result = chain.invoke({"context": context, "question": query})

        sources = [
            {
                "file": doc.metadata.get("source", "unknown"),
                "page": doc.metadata.get("page")
            }
            for doc in docs
        ]
        # Trả về dict (không phải string)
        return {"answer": result.content, "sources": sources}

    return answer_question