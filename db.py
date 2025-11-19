from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from datetime import datetime
import os

# In-memory storage as fallback
_in_memory_storage = []

def get_db():
    """
    Returns MongoDB database instance.
    If MONGO_URI environment variable is not set,
    it connects to local MongoDB.
    """
    try:
        mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
        client = MongoClient(mongo_uri, serverSelectionTimeoutMS=2000)  # 2 second timeout
        # Test connection
        client.admin.command('ping')
        print("✅ MongoDB connected successfully")
        return client["sentiment_analyzer_db"]
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        print(f"⚠️  MongoDB not available: {str(e)}")
        print("⚠️  Using in-memory storage (data will be lost on server restart)")
        return None
    except Exception as e:
        print(f"⚠️  MongoDB connection error: {str(e)}")
        print("⚠️  Using in-memory storage (data will be lost on server restart)")
        return None


def insert_record(db, record):
    """
    Insert one sentiment analysis record.
    Uses MongoDB if available, otherwise uses in-memory storage.
    """
    if db is not None:
        try:
            collection = db["sentiments"]
            collection.insert_one(record)
            print(f"✅ Record saved to MongoDB: {record.get('label', 'N/A')}")
            return True
        except Exception as e:
            print(f"⚠️  Error saving to MongoDB: {str(e)}")
            # Fall through to in-memory storage
    
    # Fallback to in-memory storage
    _in_memory_storage.append(record)
    # Keep only last 100 records in memory
    if len(_in_memory_storage) > 100:
        _in_memory_storage.pop(0)
    print(f"✅ Record saved to in-memory storage: {record.get('label', 'N/A')}")
    return True


def get_last_records(db, limit=20):
    """
    Fetch last N records sorted by created_at desc.
    Uses MongoDB if available, otherwise uses in-memory storage.
    """
    if db is not None:
        try:
            collection = db["sentiments"]
            cursor = collection.find().sort("created_at", -1).limit(limit)
            records = list(cursor)
            if records:
                print(f"✅ Retrieved {len(records)} records from MongoDB")
                return records
        except Exception as e:
            print(f"⚠️  Error reading from MongoDB: {str(e)}")
            # Fall through to in-memory storage
    
    # Fallback to in-memory storage
    records = sorted(_in_memory_storage, key=lambda x: x.get("created_at", datetime.min), reverse=True)[:limit]
    if records:
        print(f"✅ Retrieved {len(records)} records from in-memory storage")
    return records