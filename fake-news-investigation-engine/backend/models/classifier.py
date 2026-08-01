import pickle
import os
import re
import logging
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.exceptions import NotFittedError

logger = logging.getLogger(__name__)

# Lightweight lexicon used only as a fallback signal when no trained model
# is available yet. This is NOT a substitute for a properly trained
# classifier -- it just keeps the API from crashing / returning nonsense
# confidence numbers before `train()` has ever been called.
_SENSATIONAL_MARKERS = (
    "shocking", "you won't believe", "miracle cure", "secret they don't want",
    "click here", "share before it's deleted", "banned by", "doctors hate",
    "100% proven", "wake up", "mainstream media won't tell you",
)


class FakeNewsClassifier:
    def __init__(self, model_path="./data/models/trained_model.pkl"):
        self.model_path = model_path
        self.pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=5000, ngram_range=(1, 2), stop_words='english')),
            ('classifier', RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)),
        ])
        self.is_trained = False

    def train(self, texts, labels):
        """Train the classifier on labeled data (0 = real, 1 = fake)."""
        if not texts or len(texts) != len(labels):
            raise ValueError("texts and labels must be non-empty and equal length")
        self.pipeline.fit(texts, labels)
        self.is_trained = True
        self.save_model()

    def predict(self, text: str):
        """
        Predict if text is fake or real.

        Falls back to a transparent heuristic (and reports
        `model_status: "heuristic_fallback"`) when no trained model has
        been loaded, instead of throwing NotFittedError or silently
        returning garbage probabilities.
        """
        if not text or not text.strip():
            return {
                "is_fake": False,
                "confidence": 0.0,
                "fake_probability": 0.0,
                "real_probability": 1.0,
                "model_status": "empty_input",
            }

        if self.is_trained:
            try:
                prediction = self.pipeline.predict([text])[0]
                probability = self.pipeline.predict_proba([text])[0]
                return {
                    "is_fake": bool(prediction),
                    "confidence": float(max(probability)),
                    "fake_probability": float(probability[1]),
                    "real_probability": float(probability[0]),
                    "model_status": "trained_model",
                }
            except NotFittedError:
                logger.warning("Classifier flagged as trained but pipeline is not fitted; using heuristic.")
            except Exception:
                logger.exception("Classifier prediction failed; falling back to heuristic.")

        return self._heuristic_predict(text)

    def _heuristic_predict(self, text: str):
        """A crude, explainable stand-in used only until a real model is trained."""
        lowered = text.lower()
        hits = sum(1 for marker in _SENSATIONAL_MARKERS if marker in lowered)
        exclamations = text.count("!")
        all_caps_words = len(re.findall(r"\b[A-Z]{4,}\b", text))

        signal = hits * 0.15 + min(exclamations, 5) * 0.03 + min(all_caps_words, 5) * 0.02
        fake_probability = min(0.5 + signal, 0.95) if signal > 0 else 0.35
        real_probability = 1 - fake_probability

        return {
            "is_fake": fake_probability > 0.6,
            "confidence": round(max(fake_probability, real_probability), 2),
            "fake_probability": round(fake_probability, 2),
            "real_probability": round(real_probability, 2),
            "model_status": "heuristic_fallback",
        }

    def save_model(self):
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.pipeline, f)

    def load_model(self):
        """Load a pre-trained model if one exists on disk."""
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                self.pipeline = pickle.load(f)
            self.is_trained = True
            return True
        self.is_trained = False
        return False
