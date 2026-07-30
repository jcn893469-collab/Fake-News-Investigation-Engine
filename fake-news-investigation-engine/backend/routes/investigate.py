from fastapi import APIRouter, UploadFile, File
from pydantic import BaseModel
from services.investigator import InvestigationEngine

router = APIRouter(prefix="/api", tags=["investigation"])
investigation_engine = InvestigationEngine()

class InvestigationRequest(BaseModel):
    content: str
    source: str = "unknown"

@router.post("/investigate")
async def investigate(request: InvestigationRequest):
    """Investigate content for misinformation"""
    return await investigation_engine.investigate(
        content=request.content,
        source=request.source
    )

@router.post("/investigate/bulk")
async def bulk_investigate(requests: list[InvestigationRequest]):
    """Investigate multiple items"""
    results = []
    for req in requests:
        result = await investigation_engine.investigate(
            content=req.content,
            source=req.source
        )
        results.append(result)
    return {"results": results, "total": len(results)}
