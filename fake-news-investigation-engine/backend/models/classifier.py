import pickle
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
import os

class FakeNewsClassifier:
    def __init__(self, model_path="./models/trained_model.pkl"):
        self.model_path = model_path
        self.vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
        self.classifier = RandomForestClassifier(n_estimators=200, random_state=42)
        self.pipeline = Pipeline([
            ('tfidf', self.vectorizer),
            ('classifier', self.classifier)
        ])
        
    def train(self, texts, labels):
        """Train the classifier"""
        self.pipeline.fit(texts, labels)
        self.save_model()
        
    def predict(self, text):
        """Predict if text is fake or real"""
        prediction = self.pipeline.predict([text])[0]
        probability = self.pipeline.predict_proba([text])[0]
        
        return {
            "is_fake": bool(prediction),
            "confidence": float(max(probability)),
            "fake_probability": float(probability[1]),
            "real_probability": float(probability[0])
        }
    
    def save_model(self):
        """Save trained model"""
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.pipeline, f)
    
    def load_model(self):
        """Load pre-trained model"""
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                self.pipeline = pickle.load(f)
