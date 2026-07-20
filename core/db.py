import sys
import uuid
from pymongo import MongoClient
from django.conf import settings

# Global storage for mock database fallback
MOCK_STORAGE = {
    'users': [],
    'projects': [],
    'bids': [],
    'milestones': [],
    'payments': []
}

class MockCollection:
    def __init__(self, col_name):
        self.col_name = col_name

    def _get_list(self):
        return MOCK_STORAGE[self.col_name]

    def insert_one(self, document):
        if '_id' not in document:
            document['_id'] = str(uuid.uuid4())
        self._get_list().append(document.copy())
        class InsertResult:
            inserted_id = document['_id']
        return InsertResult()

    def find(self, filter=None, projection=None):
        docs = self._get_list()
        result = []
        for d in docs:
            match = True
            if filter:
                for k, v in filter.items():
                    if k == '_id' and isinstance(v, dict) and '$in' in v:
                        if d.get(k) not in v['$in']:
                            match = False
                            break
                    elif d.get(k) != v:
                        match = False
                        break
            if match:
                # Add string representation of _id if it's there
                doc_copy = d.copy()
                doc_copy['id'] = str(doc_copy['_id'])
                result.append(doc_copy)
        return result

    def find_one(self, filter=None, projection=None):
        res = self.find(filter)
        return res[0] if res else None

    def update_one(self, filter, update):
        docs = self._get_list()
        updated = False
        for d in docs:
            match = True
            for k, v in filter.items():
                if d.get(k) != v:
                    match = False
                    break
            if match:
                if '$set' in update:
                    for sk, sv in update['$set'].items():
                        d[sk] = sv
                    updated = True
                break
        class UpdateResult:
            modified_count = 1 if updated else 0
        return UpdateResult()

    def delete_one(self, filter):
        docs = self._get_list()
        deleted = False
        for idx, d in enumerate(docs):
            match = True
            for k, v in filter.items():
                if d.get(k) != v:
                    match = False
                    break
            if match:
                docs.pop(idx)
                deleted = True
                break
        class DeleteResult:
            deleted_count = 1 if deleted else 0
        return DeleteResult()

    def count_documents(self, filter=None):
        return len(self.find(filter))

class MockDatabase:
    def __getattr__(self, name):
        # Dynamically create collection list if not present
        if name not in MOCK_STORAGE:
            MOCK_STORAGE[name] = []
        return MockCollection(name)

# Active database instance resolver
_db_instance = None

def get_db():
    global _db_instance
    if _db_instance is not None:
        return _db_instance

    config = settings.MONGODB_DATABASES['default']
    try:
        # Check standard MongoDB connection with 1-second timeout
        client = MongoClient(config['URI'], serverSelectionTimeoutMS=1000)
        client.admin.command('ping')
        print(">>> Successfully connected to MongoDB server at", config['URI'])
        _db_instance = client[config['NAME']]
    except Exception as e:
        print(f">>> WARNING: MongoDB connection failed: {e}", file=sys.stderr)
        print(">>> Falling back to in-memory Mock MongoDB database structure.", file=sys.stderr)
        _db_instance = MockDatabase()
    
    return _db_instance
