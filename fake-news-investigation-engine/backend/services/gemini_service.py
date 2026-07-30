import google.generativeai as genai
from config import GEMINI_API_KEY, MODEL_NAME

genai.configure(api_key=GEMINI_API_KEY)

class GeminiService:
    def __init__(self):
        self.model = genai.GenerativeModel(MODEL_NAME)
    
    async def analyze_credibility(self, content: str, evidence: list[str]):
        """Analyze credibility using Gemini"""
        prompt = f"""
        Analyze the following content for credibility and misinformation:
        
        CONTENT: {content}
        
        SUPPORTING EVIDENCE:
        {chr(10).join([f'- {e}' for e in evidence])}
        
        Provide:
        1. Credibility Score (0-100)
        2. Fake News Category (Satire/False Connection/Misleading Content/False Context/Imposter Content/Manipulated Media)
        3. Key Findings
        4. Confidence Level (0-100)
        5. Recommendations
        
        Format as JSON.
        """
        
        response = self.model.generate_content(prompt)
        return response.text
    
    async def fact_check(self, claim: str):
        """Fact-check a specific claim"""
        prompt = f"""
        Fact-check the following claim:
        
        CLAIM: {claim}
        
        Provide:
        1. Verdict (True/False/Partially True/Unverifiable)
        2. Explanation
        3. Sources
        4. Confidence Score (0-100)
        
        Format as JSON.
        """
        
        response = self.model.generate_content(prompt)
        return response.text
    
    async def detect_bias(self, content: str):
        """Detect source bias in content"""
        prompt = f"""
        Analyze the following content for source bias:
        
        CONTENT: {content}
        
        Provide:
        1. Bias Type (Political/Commercial/Sensationalist/Neutral)
        2. Bias Level (Low/Medium/High)
        3. Indicators of Bias
        4. Neutrality Score (0-100)
        
        Format as JSON.
        """
        
        response = self.model.generate_content(prompt)
        return response.text
