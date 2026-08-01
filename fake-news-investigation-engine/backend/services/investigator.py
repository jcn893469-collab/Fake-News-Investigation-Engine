import asyncio
import logging
import uuid
from datetime import datetime, timezone

from services.rag_service import RAGService
from services.gemini_service import GeminiService
from models.classifier import FakeNewsClassifier
from config import CLASSIFIER_MODEL_PATH

logger = logging.getLogger(__name__)


def _as_percent(value, default=0.0):
    """Normalize a score to a 0-100 float regardless of whether the source
    gave it as a 0-1 fraction or a 0-100 number."""
    try:
        value = float(value)
    except (TypeError, ValueError):
        return default
    return value * 100 if 0 <= value <= 1 else value


class InvestigationEngine:
    def __init__(self):
        self.rag_service = RAGService()
        self.gemini_service = GeminiService()
        self.classifier = FakeNewsClassifier(model_path=CLASSIFIER_MODEL_PATH)

        if not self.classifier.load_model():
            logger.info("No pre-trained classifier found at %s; using heuristic fallback until trained.",
                        CLASSIFIER_MODEL_PATH)

    async def investigate(self, content: str, source: str = "user_input", article_type: str = "article"):
        """Run the full investigation pipeline (ML + RAG + multi-agent LLM analysis)."""
        if not content or not content.strip():
            raise ValueError("content must not be empty")

        investigation_id = str(uuid.uuid4())

        # Step 1: ML classification (fast, local, always available)
        ml_results = self.classifier.predict(content)

        # Step 2: Evidence retrieval. We search for evidence relevant to this
        # content BEFORE indexing it, so it isn't just matching against itself,
        # then add it to the store for future investigations to draw on.
        evidence = self.rag_service.semantic_search(content)
        self.rag_service.add_evidence(content, source, investigation_id)

        # Step 3: Run the three LLM analyses concurrently instead of serially
        credibility_data, bias_analysis, fact_check_results = await asyncio.gather(
            self.gemini_service.analyze_credibility(content, evidence['documents']),
            self.gemini_service.detect_bias(content),
            self.gemini_service.fact_check(content[:500]),
        )

        ml_fake_pct = _as_percent(ml_results['fake_probability'])
        credibility_confidence_pct = _as_percent(
            credibility_data.get('confidence_score', 0) if isinstance(credibility_data, dict) else 0
        )
        credibility_score = credibility_data.get('credibility_score') if isinstance(credibility_data, dict) else None

        # Combine the local ML signal with the LLM credibility assessment
        # (when available) rather than trusting either one in isolation.
        if credibility_score is not None:
            try:
                misinformation_signal = (ml_fake_pct + (100 - float(credibility_score))) / 2
            except (TypeError, ValueError):
                misinformation_signal = ml_fake_pct
        else:
            misinformation_signal = ml_fake_pct

        is_misinformation = misinformation_signal > 60

        investigation_report = {
            "investigation_id": investigation_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": source,
            "article_type": article_type,
            "ml_classification": ml_results,
            "credibility_analysis": credibility_data,
            "bias_detection": bias_analysis,
            "fact_check": fact_check_results,
            "evidence_retrieved": {
                "count": len(evidence['documents']),
                "sources": evidence['sources'],
            },
            "overall_verdict": {
                "is_misinformation": is_misinformation,
                "confidence_score": round(max(ml_fake_pct if ml_results['is_fake'] else 100 - ml_fake_pct,
                                               credibility_confidence_pct), 2),
                "misinformation_signal": round(misinformation_signal, 2),
                "recommendation": "Flag for review" if is_misinformation else "Likely safe to share",
            },
        }

        return investigation_report
