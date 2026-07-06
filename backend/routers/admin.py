from fastapi import APIRouter, BackgroundTasks, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import shutil
import os
from pathlib import Path
from ingest import ingest_documents

router = APIRouter()

DOCS_DIR = Path(os.getenv("DOCS_DIR", "../docs"))

@router.post("/ingest")
async def trigger_ingest(background_tasks: BackgroundTasks):
    background_tasks.add_task(ingest_documents)
    return {"message": "Đang xử lý tài liệu, vui lòng chờ..."}

@router.post("/upload")
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    # Chỉ cho phép PDF, txt, md
    allowed = {".pdf", ".txt", ".md"}
    suffix = Path(file.filename).suffix.lower()
    if suffix not in allowed:
        raise HTTPException(status_code=400, detail=f"Chỉ hỗ trợ: {', '.join(allowed)}")

    # Lưu file vào docs/uploads/
    upload_dir = DOCS_DIR / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    dest = upload_dir / file.filename

    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    # Ingest lại toàn bộ docs (chạy nền)
    background_tasks.add_task(ingest_documents)

    return JSONResponse({
        "message": f"Đã nhận '{file.filename}'. Đang xử lý...",
        "filename": file.filename
    })

@router.get("/documents")
async def list_documents():
    """Liệt kê tất cả tài liệu đã upload"""
    files = []
    if DOCS_DIR.exists():
        for f in DOCS_DIR.rglob("*"):
            if f.is_file() and f.suffix.lower() in {".pdf", ".txt", ".md"}:
                files.append({
                    "name": f.name,
                    "path": str(f.relative_to(DOCS_DIR)),
                    "size_kb": round(f.stat().st_size / 1024, 1)
                })
    return {"documents": files}