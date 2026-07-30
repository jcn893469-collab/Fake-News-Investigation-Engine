import json
from datetime import datetime
from services.rag_service import RAGService
from services.gemini_service import GeminiService
from models.classifier import FakeNewsClassifier
import uuid

class InvestigationEngine:
    def __init__(self):
        self.rag_service = RAGService()
        self.gemini_service = GeminiService()
        self.classifier = FakeNewsClassifier()
        
        # Load pre-trained model if available
        try:
            self.classifier.load_model()
        except:
            pass
    
    async def investigate(self, content: str, source: str = "user_input", article_type: str = "article"):
        """
        Complete investigation pipeline
        """
        investigation_id = str(uuid.uuid4())
        
        # Step 1: ML Classification
        ml_results = self.classifier.predict(content)
        
        # Step 2: RAG-based Evidence Retrieval
        self.rag_service.add_evidence(content, source, investigation_id)
        evidence = self.rag_service.semantic_search(content)
        
        # Step 3: Gemini Analysis
        credibility_analysis = await self.gemini_service.analyze_credibility(
            content, 
            evidence['documents']
        )
        
        fact_check_results = await self.gemini_service.fact_check(content[:200])
        bias_analysis = await self.gemini_service.detect_bias(content)
        
        # Parse results
        try:
            credibility_data = json.loads(credibility_analysis)
        except:
            credibility_data = {"error": "Failed to parse credibility analysis"}
        
        # Compile final report
        investigation_report = {
            "investigation_id": investigation_id,
            "timestamp": datetime.utcnow().isoformat(),
            "source": source,
            "article_type": article_type,
            "ml_classification": ml_results,
            "credibility_analysis": credibility_data,
            "bias_detection": bias_analysis,
            "fact_check": fact_check_results,
            "evidence_retrieved": {
                "count": len(evidence['documents']),
                "sources": evidence['sources']
            },
            "overall_verdict": {
                "is_misinformation": ml_results['fake_probability'] > 0.6,
                "confidence_score": max(
                    ml_results['confidence'],
                    credibility_data.get('confidence', 0) if isinstance(credibility_data, dict) else 0
                ),
                "recommendation": "Flag for review" if ml_results['fake_probability'] > 0.6 else "Safe to share"
            }
        }
        
        return investigation_report
