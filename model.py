from transformers import pipeline
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load HuggingFace model (sentiment-analysis)
# First time pe model download hoga (internet required)
sentiment_model = None

try:
    logger.info("Loading sentiment analysis model...")
    sentiment_model = pipeline("sentiment-analysis")
    logger.info("Model loaded successfully!")
except Exception as e:
    logger.error(f"Error loading model: {str(e)}")
    sentiment_model = None

def analyze_text(text):
    """
    Analyze sentiment using HuggingFace transformer model.
    Returns: {"label": "POSITIVE"/"NEGATIVE"/"NEUTRAL", "score": float}
    """
    if sentiment_model is None:
        raise Exception("Sentiment model not loaded. Please check if transformers library is installed correctly.")
    
    if not text or not isinstance(text, str):
        raise ValueError("Text must be a non-empty string")
    
    try:
        output = sentiment_model(text)
        
        if isinstance(output, list) and len(output) > 0:
            result = output[0]
            
            # Ensure we have the required keys
            if "label" not in result or "score" not in result:
                logger.warning(f"Unexpected output format: {result}")
                return {"label": "NEUTRAL", "score": 0.5}

            # Sometimes transformers gives only POSITIVE/NEGATIVE
            # So we convert low confidence to NEUTRAL for better readability
            score = float(result["score"])
            label = result["label"].upper()
            
            if score < 0.55:
                return {"label": "NEUTRAL", "score": score}
            
            # Map POSITIVE/NEGATIVE to our format
            if label in ["POSITIVE", "POS"]:
                return {"label": "POSITIVE", "score": score}
            elif label in ["NEGATIVE", "NEG"]:
                return {"label": "NEGATIVE", "score": score}
            else:
                return {"label": "NEUTRAL", "score": score}

        logger.warning("Empty output from sentiment model")
        return {"label": "NEUTRAL", "score": 0.0}
        
    except Exception as e:
        logger.error(f"Error during sentiment analysis: {str(e)}")
        raise Exception(f"Failed to analyze sentiment: {str(e)}")