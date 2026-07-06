from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from rag_chain import build_chain
from utils.normalize import normalize_query

router = APIRouter()
answer_question = build_chain()

class ChatRequest(BaseModel):
    query: str

@router.post("/chat")
async def chat(req: ChatRequest):
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query không được để trống")
    # Chuẩn hoá tiếng Việt không dấu
    normalized_query = normalize_query(req.query)
    
    def generate():
        try:
            result = answer_question(normalized_query)
            answer = result["answer"]
            sources = result["sources"]

            # Stream từng chữ một
            for char in answer:
                yield char

            # Sau khi stream xong, gửi sources dưới dạng JSON marker đặc biệt
            import json
            yield f"\n\n__SOURCES__{json.dumps(sources, ensure_ascii=False)}"

        except Exception as e:
            yield f"Lỗi: {str(e)}"

    return StreamingResponse(
        generate(),
        media_type="text/plain; charset=utf-8",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        }
    )