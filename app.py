from flask import Flask, request, jsonify, render_template, make_response
from model import analyze_text
from db import get_db, insert_record, get_last_records
from datetime import datetime

app = Flask(__name__, static_folder='static', template_folder='templates')
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0  # Disable caching
db = get_db()  # MongoDB connection instance

@app.after_request
def add_cache_control(response):
    """Prevent browser caching to ensure fresh content"""
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    response.headers['X-Project'] = 'Sentiment-Analyzer'
    response.headers['X-Project-ID'] = 'sentiment-analyzer-v1'
    return response

@app.route("/")
def home():
    response = make_response(render_template("index.html"))
    return response

@app.route("/analyze", methods=["POST"])
def analyze():
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400
            
        text = data.get("text", "").strip()

        if not text:
            return jsonify({"error": "No text provided"}), 400

        # Model se sentiment mil raha
        try:
            result = analyze_text(text)
        except Exception as e:
            print(f"Error in sentiment analysis: {str(e)}")
            return jsonify({"error": f"Sentiment analysis failed: {str(e)}"}), 500

        if not result or "label" not in result:
            return jsonify({"error": "Invalid result from sentiment analysis"}), 500

        record = {
            "text": text,
            "label": result["label"],
            "score": result["score"],
            "created_at": datetime.utcnow()
        }

        # Save to database (MongoDB or in-memory fallback)
        insert_record(db, record)
        # MongoDB adds _id field, convert it to string for JSON serialization
        if "_id" in record:
            record["_id"] = str(record["_id"])

        # Create response dict with serializable types
        # Convert datetime to ISO format string for JSON serialization
        created_at_str = record["created_at"].isoformat() if hasattr(record["created_at"], "isoformat") else str(record["created_at"])
        
        response_data = {
            "text": record["text"],
            "label": record["label"],
            "score": float(record["score"]),  # Ensure it's a float
            "created_at": created_at_str
        }
        
        # Add _id if it exists (MongoDB adds this)
        if "_id" in record:
            response_data["_id"] = str(record["_id"])

        return jsonify(response_data), 200
        
    except Exception as e:
        print(f"Error in analyze route: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Server error: {str(e)}"}), 500

@app.route("/history", methods=["GET"])
def history():
    try:
        limit = int(request.args.get("limit", 20))
        records = get_last_records(db, limit)

        # Convert datetime to string and ObjectId to string
        for r in records:
            if "_id" in r:
                r["_id"] = str(r["_id"])
            if "created_at" in r and hasattr(r["created_at"], "isoformat"):
                r["created_at"] = r["created_at"].isoformat()
            # Ensure score is a float
            if "score" in r:
                r["score"] = float(r["score"])

        return jsonify(records), 200
    except Exception as e:
        print(f"Error fetching history: {str(e)}")
        # Return empty list if there's an error (e.g., MongoDB not connected)
        return jsonify([]), 200

@app.route("/api/info")
def api_info():
    """API endpoint to verify this is the Sentiment Analyzer project"""
    from model import sentiment_model
    model_status = "loaded" if sentiment_model is not None else "not loaded"
    
    return jsonify({
        "project": "AI-Based Sentiment Analyzer",
        "description": "Analyze social media or product reviews to determine user sentiment",
        "technologies": ["Python", "Transformers", "Hugging Face", "Flask", "MongoDB"],
        "version": "1.0",
        "model_status": model_status
    }), 200

@app.route("/api/test", methods=["POST"])
def test_analysis():
    """Test endpoint to check if sentiment analysis is working"""
    try:
        test_text = "This is a test message. I love it!"
        result = analyze_text(test_text)
        return jsonify({
            "status": "success",
            "test_text": test_text,
            "result": result
        }), 200
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

if __name__ == "__main__":
    PORT = 5001  # Use different port to avoid conflicts
    print("\n" + "="*60)
    print("  AI-BASED SENTIMENT ANALYZER - STARTING")
    print("  Project: Sentiment Analyzer")
    print("  Technologies: Python, Transformers, Hugging Face, Flask, MongoDB")
    print("="*60)
    
    # Check if model is loaded
    from model import sentiment_model
    if sentiment_model is None:
        print("  ⚠️  WARNING: Sentiment model failed to load!")
        print("  Please check the error messages above.")
        print("  Make sure transformers and torch are installed:")
        print("  pip install transformers torch")
    else:
        print("  ✅ Sentiment model loaded successfully!")
    
    print(f"  Server: http://127.0.0.1:{PORT}")
    print(f"  Verify: http://127.0.0.1:{PORT}/api/info")
    print("="*60 + "\n")
    app.run(debug=True, host='127.0.0.1', port=PORT, use_reloader=True)