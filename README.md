# 🔍 AI Fake News Investigation Engine

A multi-agent AI system for detecting misinformation, fake news, and credibility analysis using FastAPI, Google Gemini, ChromaDB, and scikit-learn.

## 🌟 Features

✅ **Multi-Agent AI Analysis** - concurrent credibility, bias, and fact-check passes via Gemini
✅ **ML Classification** - scikit-learn classifier, with a transparent heuristic fallback before it's trained
✅ **RAG Pipeline** - ChromaDB evidence retrieval with a lightweight, offline-friendly embedding function
✅ **Live Dashboard** - real usage stats (not placeholders), backed by `/api/stats`
✅ **Batch Processing** - investigate multiple items in one request
✅ **File Support** - PDF, DOCX, TXT upload with real text extraction (not just UTF-8 decoding)
✅ **Resilient Gemini Calls** - non-blocking, retried, and JSON-safe even when the model wraps output in markdown

## 🩹 What changed in this pass

This project had a working skeleton but several bugs that would surface as soon as it was actually run:

- `gemini-pro` was retired by Google → now configurable, defaults to `gemini-2.5-flash`.
- `chromadb.Client(Settings(chroma_db_impl="duckdb+parquet"))` was removed in modern ChromaDB → switched to `PersistentClient`.
- The classifier called `.predict()` on an **untrained** pipeline → crashed with `NotFittedError`. Now falls back to a labeled heuristic (`model_status: "heuristic_fallback"`) until you train and save a real model.
- Gemini responses (`credibility`, `bias`, `fact_check`) were never JSON-parsed except credibility → all three now go through a shared, markdown-fence-safe JSON extractor.
- Synchronous Gemini SDK calls were blocking the async event loop → now run in a worker thread via `asyncio.to_thread`, with retry/backoff.
- File upload endpoint claimed to support PDF/DOCX but just did `bytes.decode('utf-8')` → now uses `pypdf` / `python-docx` for real extraction.
- `overall_verdict.confidence_score` mixed a 0–1 fraction with a 0–100 score depending on which branch ran → normalized consistently, and the frontend no longer silently mis-renders it.
- The Dashboard was permanently zeroed-out mock data → backend now tracks real stats (`/api/stats`) and the frontend polls it.
- `routes/investigate.py` defined a second, never-registered `APIRouter` that instantiated a duplicate `InvestigationEngine` → removed (dead code / footgun).
- `docker-compose.yml` referenced `./backend` and `./frontend` builds with no `Dockerfile` in either → added both.
- Dropped `langchain` + `torch` + `sentence-transformers` + unused `motor`/`pymongo` from `requirements.txt` — the app didn't touch Mongo anywhere, and the embeddings only need a `HashingVectorizer`, saving a multi-GB install and an external model download that fails on restricted networks.
- Added a small backend test suite (`backend/tests/`) covering the classifier fallback, the JSON extractor, and the API's basic error handling.

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- Google Gemini API Key ([get one here](https://ai.google.dev/))

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

python main.py
```

Backend runs on `http://localhost:8000`. Without a `GEMINI_API_KEY` set, the app still runs — the ML classifier and evidence retrieval work normally, and the three Gemini-backed analyses return `{"error": "Gemini API key not configured"}` instead of crashing the request.

### Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env   # optional, defaults to http://localhost:8000
npm start
```

Frontend runs on `http://localhost:3000`.

### Run the tests

```bash
cd backend
pip install -r requirements.txt
pytest -q
```

## 📚 API Endpoints

### `POST /api/investigate`
```json
{
  "content": "Your article text here",
  "source": "website_name",
  "article_type": "article"
}
```

### `POST /api/investigate/file`
Multipart upload (`.pdf`, `.docx`, `.txt`), max 10MB by default.

### `POST /api/batch-investigate`
Array of the same shape as `/api/investigate`, max 25 items per call.

### `GET /api/stats`
Real aggregate stats used by the Dashboard tab.

### `GET /api/health`
Liveness + whether `GEMINI_API_KEY` is configured.

## 🛠 Technology Stack

**Backend:** FastAPI · ChromaDB · scikit-learn · Google Gemini API
**Frontend:** React 18 · Fetch API

## 📊 Project Structure

```
fake-news-investigation-engine/
├── backend/
│   ├── models/classifier.py
│   ├── services/{investigator,gemini_service,rag_service}.py
│   ├── tests/
│   ├── main.py
│   ├── config.py
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/{components,styles}/
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
└── README.md
```

## 🔑 Environment Variables

**Backend (`.env`):**
```
GEMINI_API_KEY=your_key_here
GEMINI_MODEL_NAME=gemini-2.5-flash
CHROMA_DB_PATH=./data/chroma_db
CLASSIFIER_MODEL_PATH=./data/models/trained_model.pkl
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
DEBUG=False
```

**Frontend (`.env`):**
```
REACT_APP_API_URL=http://localhost:8000
```

## 🚢 Docker Deployment

```bash
docker-compose up --build
```

## 🧠 Training the classifier

Out of the box, `FakeNewsClassifier` runs in `heuristic_fallback` mode (a small keyword/formatting heuristic) so the API never crashes on an untrained model — but it's not a substitute for a real classifier. Train one with your own labeled dataset:

```python
from models.classifier import FakeNewsClassifier

clf = FakeNewsClassifier(model_path="./data/models/trained_model.pkl")
clf.train(texts, labels)  # labels: 0 = real, 1 = fake
```

Once saved, `InvestigationEngine` picks it up automatically on next startup (`model_status: "trained_model"` in responses).

## 📝 License

MIT License.

## 📧 Contact

jcn893469@gmail.com
