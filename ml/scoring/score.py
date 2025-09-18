# ml/scoring/score.py
import json
import numpy as np
import joblib
import logging
import os

def init():
    """Initialize the model"""
    global model
    
    # Load model from registered path
    model_path = os.path.join(os.getenv("AZUREML_MODEL_DIR"), "intent_classifier.joblib")
    model = joblib.load(model_path)
    logging.info("Model loaded successfully")

def run(raw_data):
    """Score the model"""
    try:
        data = json.loads(raw_data)
        
        # Get text data
        if isinstance(data, dict) and "data" in data:
            texts = data["data"]
        elif isinstance(data, list):
            texts = data
        else:
            texts = [data]
        
        # Make predictions
        predictions = model.predict(texts)
        probabilities = model.predict_proba(texts)
        
        # Format response
        results = []
        for text, pred, probs in zip(texts, predictions, probabilities):
            results.append({
                "text": text,
                "intent": pred,
                "confidence": float(max(probs)),
                "probabilities": {
                    class_name: float(prob) 
                    for class_name, prob in zip(model.classes_, probs)
                }
            })
        
        return json.dumps({"results": results})
        
    except Exception as e:
        error_msg = f"Scoring error: {str(e)}"
        logging.error(error_msg)
        return json.dumps({"error": error_msg})
