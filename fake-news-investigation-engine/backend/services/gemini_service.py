import asyncio
import json
import logging
import re

import google.generativeai as genai
from config import GEMINI_API_KEY, MODEL_NAME, GEMINI_MAX_RETRIES

logger = logging.getLogger(__name__)

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


def extract_json(raw_text: str):
    """
    Gemini often wraps JSON in ```json ... ``` fences or adds stray prose.
    Pull out the first {...} / [...] block and parse it; fall back to a
    structured error object instead of letting downstream code choke on
    a raw markdown string.
    """
    if not raw_text:
        return {"error": "Empty response from model"}

    cleaned = re.sub(r"^```(?:json)?|```$", "", raw_text.strip(), flags=re.MULTILINE).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    match = re.search(r"(\{.*\}|\[.*\])", cleaned, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    logger.warning("Could not parse JSON from Gemini response; returning raw text.")
    return {"error": "Failed to parse model response as JSON", "raw_response": cleaned[:1000]}


class GeminiService:
    def __init__(self):
        self.enabled = bool(GEMINI_API_KEY)
        if self.enabled:
            self.model = genai.GenerativeModel(MODEL_NAME)
        else:
            logger.warning("GEMINI_API_KEY not set -- GeminiService running in disabled mode.")
            self.model = None

    async def _generate(self, prompt: str) -> str:
        """Run the (synchronous) SDK call in a worker thread with retries so it
        never blocks the FastAPI event loop and transient errors don't 500 the request."""
        if not self.enabled:
            return json.dumps({"error": "Gemini API key not configured"})

        last_error = None
        for attempt in range(GEMINI_MAX_RETRIES + 1):
            try:
                response = await asyncio.to_thread(self.model.generate_content, prompt)
                return response.text
            except Exception as exc:  # network errors, rate limits, safety blocks, etc.
                last_error = exc
                logger.warning("Gemini call failed (attempt %d/%d): %s", attempt + 1, GEMINI_MAX_RETRIES + 1, exc)
                if attempt < GEMINI_MAX_RETRIES:
                    await asyncio.sleep(1.5 * (attempt + 1))

        return json.dumps({"error": f"Gemini API call failed: {last_error}"})

    async def analyze_credibility(self, content: str, evidence: list):
        """Analyze credibility using Gemini. Returns a parsed dict."""
        evidence_block = "\n".join(f"- {e}" for e in evidence) if evidence else "(no supporting evidence found)"
        prompt = f"""
        Analyze the following content for credibility and misinformation.

        CONTENT: {content[:4000]}

        SUPPORTING EVIDENCE:
        {evidence_block}

        Respond with ONLY a JSON object (no markdown fences, no commentary) with keys:
        "credibility_score" (0-100 integer),
        "fake_news_category" (one of: Satire, False Connection, Misleading Content, False Context, Imposter Content, Manipulated Media, None),
        "key_findings" (array of short strings),
        "confidence_score" (0-100 integer),
        "recommendations" (short string)
        """
        raw = await self._generate(prompt)
        return extract_json(raw)

    async def fact_check(self, claim: str):
        """Fact-check a specific claim. Returns a parsed dict."""
        prompt = f"""
        Fact-check the following claim.

        CLAIM: {claim[:1000]}

        Respond with ONLY a JSON object (no markdown fences, no commentary) with keys:
        "verdict" (one of: True, False, Partially True, Unverifiable),
        "explanation" (short string),
        "sources" (array of short strings, may be empty),
        "confidence_score" (0-100 integer)
        """
        raw = await self._generate(prompt)
        return extract_json(raw)

    async def detect_bias(self, content: str):
        """Detect source bias in content. Returns a parsed dict."""
        prompt = f"""
        Analyze the following content for source bias.

        CONTENT: {content[:4000]}

        Respond with ONLY a JSON object (no markdown fences, no commentary) with keys:
        "bias_type" (one of: Political, Commercial, Sensationalist, Neutral),
        "bias_level" (one of: Low, Medium, High),
        "indicators" (array of short strings),
        "neutrality_score" (0-100 integer)
        """
        raw = await self._generate(prompt)
        return extract_json(raw)
