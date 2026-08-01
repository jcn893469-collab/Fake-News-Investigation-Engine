import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from io import BytesIO

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from config import ALLOWED_ORIGINS, MAX_FILE_SIZE, GEMINI_API_KEY
from services.investigator import InvestigationEngine

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("fake-news-engine")

investigation_engine: InvestigationEngine | None = None

# In-memory stats. Fine for a demo/single-process deployment; swap for a real
# DB (the docker-compose already ships MongoDB) if you need this to survive
# restarts or scale beyond one worker.
stats = {
    "total_investigations": 0,
    "misinformation_detected": 0,
    "confidence_sum": 0.0,
    "recent": [],  # most recent N summaries
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    global investigation_engine
    if not GEMINI_API_KEY:
        logger.warning(
            "GEMINI_API_KEY is not set. Credibility/bias/fact-check analysis "
            "will return an 'API key not configured' error until it is."
        )
    investigation_engine = InvestigationEngine()
    logger.info("Investigation engine initialized.")
    yield


app = FastAPI(
    title="AI Fake News Investigation Engine",
    version="1.1.0",
    description="Multi-agent AI system for fact-checking and misinformation detection",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class NewsItem(BaseModel):
    content: str = Field(..., min_length=1, max_length=50000)
    source: str = "user_input"
    article_type: str = "article"  # article or tweet


def _record_stats(result: dict):
    stats["total_investigations"] += 1
    verdict = result.get("overall_verdict", {})
    if verdict.get("is_misinformation"):
        stats["misinformation_detected"] += 1
    stats["confidence_sum"] += verdict.get("confidence_score", 0)
    stats["recent"].insert(0, {
        "investigation_id": result.get("investigation_id"),
        "source": result.get("source"),
        "is_misinformation": verdict.get("is_misinformation"),
        "confidence_score": verdict.get("confidence_score"),
        "timestamp": result.get("timestamp"),
    })
    stats["recent"] = stats["recent"][:20]


def _extract_text_from_upload(filename: str, raw_bytes: bytes) -> str:
    """Extract plain text from an uploaded TXT/PDF/DOCX file."""
    lower = (filename or "").lower()

    if lower.endswith(".txt") or lower.endswith(".md"):
        return raw_bytes.decode("utf-8", errors="ignore")

    if lower.endswith(".pdf"):
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise HTTPException(status_code=500, detail="PDF support requires 'pypdf' to be installed") from exc
        reader = PdfReader(BytesIO(raw_bytes))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        if not text.strip():
            raise HTTPException(status_code=422, detail="Could not extract any text from this PDF (it may be scanned/image-only)")
        return text

    if lower.endswith(".docx"):
        try:
            import docx
        except ImportError as exc:
            raise HTTPException(status_code=500, detail="DOCX support requires 'python-docx' to be installed") from exc
        document = docx.Document(BytesIO(raw_bytes))
        return "\n".join(p.text for p in document.paragraphs)

    # Fall back to best-effort UTF-8 decoding for anything else.
    try:
        return raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=415, detail="Unsupported file type. Please upload a .txt, .pdf, or .docx file.")


@app.get("/")
async def root():
    return {"message": "AI Fake News Investigation Engine is running"}


@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "fake-news-engine",
        "gemini_configured": bool(GEMINI_API_KEY),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/api/stats")
async def get_stats():
    total = stats["total_investigations"]
    return {
        "totalInvestigations": total,
        "misinformationDetected": stats["misinformation_detected"],
        "averageConfidence": round(stats["confidence_sum"] / total, 2) if total else 0,
        "recent": stats["recent"],
    }


@app.post("/api/investigate")
async def investigate_content(news_item: NewsItem):
    """
    Investigate content for misinformation.
    Returns: credibility_score, fake_news_category, findings, confidence_score
    """
    try:
        results = await investigation_engine.investigate(
            content=news_item.content,
            source=news_item.source,
            article_type=news_item.article_type,
        )
        _record_stats(results)
        return JSONResponse(status_code=200, content=results)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.exception("Investigation failed")
        raise HTTPException(status_code=500, detail=f"Investigation failed: {e}")


@app.post("/api/investigate/file")
async def investigate_file(file: UploadFile = File(...)):
    """Upload and investigate a file (PDF/DOCX/TXT)."""
    raw = await file.read()
    if len(raw) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail=f"File exceeds max size of {MAX_FILE_SIZE // (1024*1024)}MB")

    text_content = _extract_text_from_upload(file.filename, raw)
    if not text_content.strip():
        raise HTTPException(status_code=422, detail="No readable text found in the uploaded file")

    try:
        results = await investigation_engine.investigate(
            content=text_content,
            source=file.filename,
            article_type="document",
        )
        _record_stats(results)
        return JSONResponse(status_code=200, content=results)
    except Exception as e:
        logger.exception("File investigation failed")
        raise HTTPException(status_code=500, detail=f"File processing error: {e}")


@app.post("/api/batch-investigate")
async def batch_investigate(items: list[NewsItem]):
    """Investigate multiple items in batch."""
    if not items:
        raise HTTPException(status_code=422, detail="At least one item is required")
    if len(items) > 25:
        raise HTTPException(status_code=422, detail="Batch size limited to 25 items per request")

    results = []
    errors = []
    for idx, item in enumerate(items):
        try:
            result = await investigation_engine.investigate(
                content=item.content,
                source=item.source,
                article_type=item.article_type,
            )
            _record_stats(result)
            results.append(result)
        except Exception as e:
            logger.exception("Batch item %d failed", idx)
            errors.append({"index": idx, "source": item.source, "error": str(e)})

    return JSONResponse(status_code=200, content={"results": results, "errors": errors, "total": len(items)})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000)
