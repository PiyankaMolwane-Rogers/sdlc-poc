"""
Enhanced Cache System - Includes LLM Parameters in Hash
"""

import hashlib
import json
import os
import pickle
from datetime import datetime
from typing import Optional, Dict, Any

class EnhancedResponseCache:
    def __init__(self, cache_dir: str = "cache"):
        self.cache_dir = cache_dir
        self.cache_file = os.path.join(cache_dir, "enhanced_response_cache.pkl")
        self.cache_data = {}
        self._load_cache()
        
    def _generate_hash(self, input_text: str, llm_params: Dict[str, Any] = None, context: str = None, doc_id: str = None) -> str:
        """Generate hash including LLM parameters, context, and document ID"""
        normalized_text = ' '.join(input_text.strip().split())
        
        # Build comprehensive hash components
        hash_components = [normalized_text]
        
        # Include LLM parameters
        if llm_params:
            param_string = json.dumps(llm_params, sort_keys=True)
            hash_components.append(f"params:{param_string}")
        
        # Include user context (CRITICAL for language differentiation)
        if context:
            hash_components.append(f"context:{context.strip().lower()}")
        
        # Include document identifier
        if doc_id:
            hash_components.append(f"doc:{doc_id}")
        
        # Add timestamp component to prevent cross-session pollution
        session_id = datetime.now().strftime("%Y%m%d_%H")
        hash_components.append(f"session:{session_id}")
        
        combined_input = "|".join(hash_components)
        return hashlib.sha256(combined_input.encode()).hexdigest()
    
    def get_response(self, input_text: str, llm_params: Dict[str, Any] = None, context: str = None, doc_id: str = None) -> Optional[str]:
        """Get cached response including LLM parameters"""
        print(f"\n🔍 [ENHANCED_CACHE] get_response() called")
        print(f"   Input length: {len(input_text)} chars")
        print(f"   LLM params: {llm_params}")
        
        input_hash = self._generate_hash(input_text, llm_params, context, doc_id)
        print(f"   Generated hash: {input_hash[:12]}...")
        
        if input_hash in self.cache_data:
            cached_entry = self.cache_data[input_hash]
            print(f"🎯 CACHE HIT: Using cached response (hash: {input_hash[:8]})")
            print(f"   Cached timestamp: {cached_entry.get('timestamp', 'unknown')}")
            print(f"   Response length: {len(cached_entry['response'])} chars")
            return cached_entry['response']
        
        print(f"🔍 CACHE MISS: No cached response found (hash: {input_hash[:8]})")
        print(f"   Total cache entries: {len(self.cache_data)}")
        return None
    
    def store_response(self, input_text: str, response: str, llm_params: Dict[str, Any] = None, context: str = None, doc_id: str = None):
        """Store response with LLM parameters"""
        print(f"\n💾 [ENHANCED_CACHE] store_response() called")
        print(f"   Input length: {len(input_text)} chars")
        print(f"   Response length: {len(response)} chars")
        print(f"   LLM params: {llm_params}")
        
        input_hash = self._generate_hash(input_text, llm_params, context, doc_id)
        print(f"   Generated hash: {input_hash[:12]}...")
        
        self.cache_data[input_hash] = {
            'response': response,
            'timestamp': datetime.now().isoformat(),
            'llm_params': llm_params,
            'input_preview': input_text[:100] + "..." if len(input_text) > 100 else input_text
        }
        
        print(f"💾 CACHED: Stored response with params (hash: {input_hash[:8]})")
        print(f"   Cache size now: {len(self.cache_data)} entries")
        self._save_cache()
    
    def _load_cache(self):
        try:
            if os.path.exists(self.cache_file):
                with open(self.cache_file, 'rb') as f:
                    self.cache_data = pickle.load(f)
                print(f"📦 Loaded {len(self.cache_data)} cached responses")
            else:
                self.cache_data = {}
        except Exception as e:
            print(f"⚠️ Cache load error: {e}")
            self.cache_data = {}
    
    def _save_cache(self):
        try:
            os.makedirs(self.cache_dir, exist_ok=True)
            with open(self.cache_file, 'wb') as f:
                pickle.dump(self.cache_data, f)
        except Exception as e:
            print(f"⚠️ Cache save error: {e}")

# Global instance
enhanced_cache = EnhancedResponseCache()