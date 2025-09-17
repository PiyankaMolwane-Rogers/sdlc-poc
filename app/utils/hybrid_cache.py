"""
Hybrid Cache System - Combines File + Database + Memory
Maximum consistency with fallback protection
"""

import hashlib
import json
import os
from datetime import datetime
from typing import Optional

class HybridCache:
    def __init__(self):
        self.memory_cache = {}  # L1 Cache
        self.max_memory_entries = 100
        
        # Try to initialize database cache
        try:
            from app.utils.db_cache import db_cache
            self.db_cache = db_cache
            self.has_db = True
        except:
            self.has_db = False
        
        # File cache as fallback
        try:
            from app.utils.response_cache import response_cache
            self.file_cache = response_cache
            self.has_file = True
        except:
            self.has_file = False
    
    def _generate_hash(self, input_text: str) -> str:
        normalized = ' '.join(input_text.strip().split())
        return hashlib.sha256(normalized.encode()).hexdigest()
    
    def get_response(self, input_text: str, tenant_id: int = 1) -> Optional[str]:
        content_hash = self._generate_hash(input_text)
        
        # L1: Memory cache (fastest)
        if content_hash in self.memory_cache:
            print(f"🚀 MEMORY HIT: {content_hash[:8]}")
            return self.memory_cache[content_hash]['response']
        
        # L2: Database cache (most reliable)
        if self.has_db:
            db_response = self.db_cache.get_response(input_text, tenant_id)
            if db_response:
                # Store in memory for next time
                self._store_in_memory(content_hash, db_response)
                return db_response
        
        # L3: File cache (fallback)
        if self.has_file:
            file_response = self.file_cache.get_response(input_text)
            if file_response:
                # Store in higher levels
                self._store_in_memory(content_hash, file_response)
                if self.has_db:
                    self.db_cache.store_response(input_text, file_response, tenant_id)
                return file_response
        
        print(f"🔍 CACHE MISS: {content_hash[:8]}")
        return None
    
    def store_response(self, input_text: str, response: str, tenant_id: int = 1):
        content_hash = self._generate_hash(input_text)
        
        # Store in all available caches
        self._store_in_memory(content_hash, response)
        
        if self.has_db:
            self.db_cache.store_response(input_text, response, tenant_id)
        
        if self.has_file:
            self.file_cache.store_response(input_text, response)
        
        print(f"💾 HYBRID CACHED: {content_hash[:8]}")
    
    def _store_in_memory(self, content_hash: str, response: str):
        # LRU eviction if memory full
        if len(self.memory_cache) >= self.max_memory_entries:
            oldest_key = min(self.memory_cache.keys(), 
                           key=lambda k: self.memory_cache[k]['timestamp'])
            del self.memory_cache[oldest_key]
        
        self.memory_cache[content_hash] = {
            'response': response,
            'timestamp': datetime.now()
        }

# Global instance
hybrid_cache = HybridCache()