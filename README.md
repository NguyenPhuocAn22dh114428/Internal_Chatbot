# Trợ lý Nội bộ — Internal RAG Chatbot

> Hệ thống chatbot tra cứu tài liệu nội bộ doanh nghiệp, xây dựng trên nền RAG (Retrieval-Augmented Generation). Nhân viên có thể hỏi về chính sách nhân sự, quy trình IT, tài chính, kinh doanh — và nhận câu trả lời chính xác kèm nguồn tài liệu tham chiếu.

---

## Tính năng

- **Tra cứu ngữ nghĩa** — tìm kiếm theo ý nghĩa, không chỉ từ khóa
- **Trả lời theo tài liệu thật** — mọi câu trả lời đều có nguồn tài liệu đính kèm
- **Streaming response** — hiển thị từng chữ như ChatGPT
- **Hỗ trợ tiếng Việt không dấu** — tự động chuẩn hóa trước khi tra cứu
- **Upload tài liệu trực tiếp** — PDF, TXT, Markdown từ giao diện chat
- **Markdown rendering** — câu trả lời có bảng, danh sách, code block
- **Lưu lịch sử nhiều đoạn chat** — mỗi đoạn chat riêng biệt, lưu qua localStorage
- **Copy & Feedback** — copy câu trả lời, đánh giá 👍👎 từng câu

---

## Kiến trúc hệ thống

```
Tài liệu nội bộ (PDF/TXT/MD)
        │
        ▼
  [ Ingestion Pipeline ]
  DirectoryLoader → TextSplitter → HuggingFace Embeddings → ChromaDB
        │
        ▼
  [ Runtime Pipeline ]
  User Query → Normalize (underthesea) → Vector Search → Context Builder
        │
        ▼
  [ LLM ] Groq (llama-3.1-8b-instant)
        │
        ▼
  Streaming Response + Sources
```

---

## Tech Stack

| Thành phần | Công nghệ |
|---|---|
| Backend | FastAPI + Python 3.12 |
| RAG Framework | LangChain |
| Vector Database | ChromaDB (local) |
| Embedding Model | `paraphrase-multilingual-MiniLM-L12-v2` (HuggingFace) |
| LLM | Groq API — `llama-3.1-8b-instant` |
| NLP tiếng Việt | underthesea |
| Frontend | Next.js 16 + TypeScript |
| Font | Fraunces (serif) + Inter |

---

## Cấu trúc thư mục

```
chatbot-noi-bo/
├── backend/
│   ├── main.py              # FastAPI app entry point
│   ├── ingest.py            # Document ingestion pipeline
│   ├── rag_chain.py         # RAG chain với LangChain
│   ├── routers/
│   │   ├── chat.py          # POST /api/chat — streaming endpoint
│   │   └── admin.py         # POST /api/admin/upload, GET /api/admin/documents
│   ├── services/
│   │   └── retriever.py     # Vector retriever config
│   └── utils/
│       └── normalize.py     # Chuẩn hóa tiếng Việt không dấu
├── frontend/
│   ├── app/
│   │   ├── page.tsx         # Giao diện chat chính
│   │   ├── layout.tsx
│   │   └── globals.css
│   └── lib/
│       └── api.ts           # Fetch helper + streaming client
├── docs/                    # Tài liệu nội bộ (không commit)
│   ├── hr/
│   ├── it/
│   ├── sales/
│   └── finance/
├── .env.example             # Template biến môi trường
├── .gitignore
├── requirements.txt
└── docker-compose.yml
```

---

## Cài đặt & Chạy

### Yêu cầu hệ thống

- Python 3.10+
- Node.js 18+
- Git

### 1. Clone repository

```bash
git clone https://github.com/<your-username>/chatbot-noi-bo.git
cd chatbot-noi-bo
```

### 2. Cấu hình môi trường

```bash
cp .env.example .env
```

Mở `.env` và điền các giá trị:

```env
GROQ_API_KEY=gsk_...        # Lấy tại console.groq.com
CHROMA_DB_DIR=./db
DOCS_DIR=../docs
CHUNK_SIZE=500
CHUNK_OVERLAP=50
RETRIEVER_K=4
ALLOWED_ORIGINS=http://localhost:3000
```

### 3. Cài đặt backend

```bash
pip install -r requirements.txt
```

### 4. Thêm tài liệu nội bộ

Bỏ file `.pdf`, `.txt`, hoặc `.md` vào thư mục `docs/`:

```
docs/
├── hr/chinh-sach-nhan-su.txt
├── it/huong-dan-it.txt
├── sales/quy-trinh-ban-hang.txt
└── finance/quy-dinh-tai-chinh.txt
```

### 5. Chạy ingestion

```bash
cd backend
python ingest.py
```

```
Loaded 4 pages
Created 32 chunks
Saved to ./db
```

### 6. Chạy backend

```bash
uvicorn main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### 7. Cài đặt & chạy frontend

```bash
cd frontend
npm install
npm run dev
```

Mở trình duyệt: **http://localhost:3000**

---

## Biến môi trường

| Biến | Mô tả | Mặc định |
|---|---|---|
| `GROQ_API_KEY` | API key từ console.groq.com | bắt buộc |
| `CHROMA_DB_DIR` | Thư mục lưu vector database | `./db` |
| `DOCS_DIR` | Thư mục chứa tài liệu nội bộ | `../docs` |
| `CHUNK_SIZE` | Kích thước mỗi đoạn văn bản | `500` |
| `CHUNK_OVERLAP` | Độ chồng lấp giữa các đoạn | `50` |
| `RETRIEVER_K` | Số đoạn tài liệu lấy ra mỗi query | `4` |
| `ALLOWED_ORIGINS` | CORS origins cho phép | `http://localhost:3000` |

---

## API Endpoints

| Method | Endpoint | Mô tả |
|---|---|---|
| `POST` | `/api/chat` | Gửi câu hỏi, nhận streaming response |
| `GET` | `/health` | Kiểm tra trạng thái server |
| `POST` | `/api/admin/upload` | Upload tài liệu mới (PDF/TXT/MD) |
| `GET` | `/api/admin/documents` | Danh sách tài liệu đã ingest |
| `POST` | `/api/admin/ingest` | Trigger ingest lại toàn bộ tài liệu |

### Ví dụ gọi API

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "Tôi được nghỉ bao nhiêu ngày phép?"}'
```

---

## Thêm tài liệu mới

**Cách 1 — Từ giao diện chat:** nhấn nút 📎 và chọn file (PDF, TXT, MD). Hệ thống tự ingest trong nền.

**Cách 2 — Thủ công:**
```bash
# Copy file vào docs/
cp tai-lieu-moi.pdf docs/hr/

# Xoá DB cũ và ingest lại
cd backend
python ingest.py
```

---

## Deploy với Docker

```bash
docker-compose up --build
```

- Backend: http://localhost:8000
- Frontend: http://localhost:3000

---

## Lộ trình phát triển

- [x] RAG pipeline cơ bản
- [x] Streaming response
- [x] Markdown rendering
- [x] Upload tài liệu từ giao diện
- [x] Lưu lịch sử nhiều đoạn chat
- [x] Copy & Feedback
- [x] Hỗ trợ tiếng Việt không dấu
- [ ] Đăng nhập SSO (Google/Microsoft)
- [ ] Phân quyền theo phòng ban
- [ ] Audit log câu hỏi
- [ ] Dashboard analytics
- [ ] Tích hợp Slack / Microsoft Teams

---

## Đóng góp

1. Fork repository
2. Tạo branch: `git checkout -b feature/ten-tinh-nang`
3. Commit: `git commit -m "feat: mô tả tính năng"`
4. Push: `git push origin feature/ten-tinh-nang`
5. Tạo Pull Request

---

## License

MIT License — tự do sử dụng, chỉnh sửa và phân phối.