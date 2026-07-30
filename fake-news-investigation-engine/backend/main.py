from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from services.investigator import InvestigationEngine

load_dotenv()

app = FastAPI(
    title="AI Fake News Investigation Engine",
    version="1.0.0",
    description="Multi-agent AI system for fact-checking and misinformation detection"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Investigation Engine
investigation_engine = InvestigationEngine()

class NewsItem(BaseModel):
    content: str
    source: str = "user_input"
    article_type: str = "article"  # article or tweet

@app.get("/")
async def root():
    return {"message": "AI Fake News Investigation Engine is running"}

@app.post("/api/investigate")
async def investigate_content(news_item: NewsItem):
    """
    Investigate content for misinformation
    Returns: credibility_score, fake_news_category, findings, confidence_score
    """
    try:
        results = await investigation_engine.investigate(
            content=news_item.content,
            source=news_item.source,
            article_type=news_item.article_type
        )
        return JSONResponse(status_code=200, content=results)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/investigate/file")
async def investigate_file(file: UploadFile = File(...)):
    """
    Upload and investigate a file (PDF/DOCX/TXT)
    """
    try:
        content = await file.read()
        text_content = content.decode('utf-8')
        
        results = await investigation_engine.investigate(
            content=text_content,
            source=file.filename,
            article_type="document"
        )
        return JSONResponse(status_code=200, content=results)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File processing error: {str(e)}")

@app.post("/api/batch-investigate")
async def batch_investigate(items: list[NewsItem]):
    """
    Investigate multiple items in batch
    """
    try:
        results = []
        for item in items:
            result = await investigation_engine.investigate(
                content=item.content,
                source=item.source,
                article_type=item.article_type
            )
            results.append(result)
        return JSONResponse(status_code=200, content={"results": results})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "fake-news-engine"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
