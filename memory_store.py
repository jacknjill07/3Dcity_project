# Vector Memory & State Cache Database Manager
import json

class MemoryStore:
    def __init__(self, db_path="memory.db"):
        self.db_path = db_path
        self.cache = {}

    def save_vector_state(self, key, vector):
        self.cache[key] = vector
        return True

    def query_similar_context(self, embedding):
        if not self.cache:
            return []
        return [k for k in self.cache.keys()][:3]