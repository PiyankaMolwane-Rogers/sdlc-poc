"""
Enterprise Smart Cache System - Collision-resistant, context-aware caching
"""

import hashlib
import json
import os
import pickle
import re
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
import threading
from collections import OrderedDict

from .smart_semantic_extractor import SmartSemanticExtractor
from .cache_models import CacheEntry, CacheRequest, DocumentFingerprint, CacheStats

class EnterpriseSmartCache:
    def __init__(self, cache_dir: str = "smart_cache", max_size_mb: int = 500, max_entries: int = 1000):
        self.cache_dir = cache_dir
        self.max_size_mb = max_size_mb
        self.max_entries = max_entries
        self.cache_file = os.path.join(cache_dir, "enterprise_cache.pkl")
        
        # Thread-safe cache storage
        self.cache_data: OrderedDict[str, CacheEntry] = OrderedDict()
        self.cache_lock = threading.RLock()
        
        # Components
        self.semantic_extractor = SmartSemanticExtractor()
        self.stats = CacheStats()
        
        # Load existing cache
        self._load_cache()
        
        print(f"🚀 Enterprise Smart Cache initialized")
        print(f"   Max size: {max_size_mb}MB, Max entries: {max_entries}")
        print(f"   Loaded: {len(self.cache_data)} existing entries")
    
    def get_or_generate(self, document_content: str, context: str, llm_params: Dict[str, Any], 
                       metadata: Dict[str, Any], generator_func) -> str:
        """Main entry point - get cached response or generate new"""
        
        with self.cache_lock:
            self.stats.total_requests += 1
            
            try:
                # Create cache request
                cache_request = CacheRequest(
                    cache_key="",  # Will be generated
                    context=context,
                    llm_params=llm_params,
                    document_content=document_content,
                    metadata=metadata
                )
                
                # Generate composite hash
                cache_key = self._generate_composite_hash(document_content, context, llm_params, metadata)
                cache_request.cache_key = cache_key
                
                print(f"\n🔍 [SMART_CACHE] Cache lookup")
                print(f"   Key: {cache_key[:12]}...")
                print(f"   Context: {context[:50]}...")
                
                # Check cache with validation layers
                cached_entry = self._get_validated_cache_entry(cache_request)
                
                if cached_entry:
                    self.stats.cache_hits += 1
                    self._update_access_stats(cache_key)
                    print(f"🎯 CACHE HIT: Using cached response")
                    print(f"   Age: {(datetime.now() - cached_entry.timestamp).total_seconds() / 3600:.1f}h")
                    print(f"   Size: {len(cached_entry.response)} chars")
                    return cached_entry.response
                
                # Cache miss - generate new response
                self.stats.cache_misses += 1
                print(f"🔍 CACHE MISS: Generating new response")
                
                new_response = generator_func()
                
                # Store with validation
                self._store_with_validation(cache_key, new_response, context, llm_params, metadata, document_content)
                
                return new_response
                
            except Exception as e:
                print(f"❌ Cache error: {e}")
                # Fallback: always generate new on any cache error
                return generator_func()
    
    def _generate_composite_hash(self, document_content: str, context: str, 
                                llm_params: Dict[str, Any], metadata: Dict[str, Any]) -> str:
        """Generate collision-resistant hash with multiple dimensions"""
        
        # Document fingerprint
        doc_fingerprint = self._create_document_fingerprint(document_content, metadata)
        
        # Context semantic fingerprint
        context_fingerprint = self._create_context_fingerprint(context)
        
        # LLM parameters fingerprint
        llm_fingerprint = self._create_llm_fingerprint(llm_params)
        
        # Temporal fingerprint (session-based)
        temporal_fingerprint = self._create_temporal_fingerprint()
        
        # Combine all dimensions
        composite_key = f"{doc_fingerprint}|{context_fingerprint}|{llm_fingerprint}|{temporal_fingerprint}"
        
        return hashlib.sha256(composite_key.encode()).hexdigest()
    
    def _create_document_fingerprint(self, content: str, metadata: Dict[str, Any]) -> str:
        """Create unique document identity"""
        
        # Content analysis
        content_hash = hashlib.md5(content.encode()).hexdigest()
        structure_hash = self._analyze_document_structure(content)
        
        fingerprint_data = {
            'content_hash': content_hash,
            'size': len(content),
            'filename': metadata.get('filename', ''),
            'file_type': metadata.get('type', ''),
            'checksum': metadata.get('checksum', ''),
            'structure_hash': structure_hash
        }
        
        return json.dumps(fingerprint_data, sort_keys=True)
    
    def _create_context_fingerprint(self, context: str) -> str:
        """Extract semantic meaning from context"""
        
        # Normalize context
        normalized = self.semantic_extractor.normalize_context(context)
        
        # Extract semantic categories
        semantics = self.semantic_extractor.extract_semantics(normalized)
        
        # Create semantic signature
        return json.dumps(semantics, sort_keys=True)
    
    def _create_llm_fingerprint(self, llm_params: Dict[str, Any]) -> str:
        """Create LLM parameters fingerprint"""
        
        # Only include parameters that affect output
        relevant_params = {
            'temperature': llm_params.get('temperature', 0.0),
            'max_tokens': llm_params.get('max_tokens', 8000),
            'top_p': llm_params.get('top_p', 1.0),
            'engine': llm_params.get('engine', 'gpt-4'),
            'seed': llm_params.get('seed', None)
        }
        
        return json.dumps(relevant_params, sort_keys=True)
    
    def _create_temporal_fingerprint(self) -> str:
        """Create session-based temporal fingerprint"""
        
        # Use hour-based session to prevent cross-session pollution
        session_id = datetime.now().strftime("%Y%m%d_%H")
        return f"session:{session_id}"
    
    def _analyze_document_structure(self, content: str) -> str:
        """Analyze document structure for fingerprinting"""
        
        # Count different structural elements
        structure_info = {
            'lines': len(content.split('\n')),
            'words': len(content.split()),
            'sections': len(re.findall(r'\n\s*\d+\.', content)),
            'headers': len(re.findall(r'\n\s*[A-Z][A-Z\s]+\n', content)),
            'bullets': len(re.findall(r'\n\s*[-*•]', content))
        }
        
        return json.dumps(structure_info, sort_keys=True)
    
    def _get_validated_cache_entry(self, cache_request: CacheRequest) -> Optional[CacheEntry]:
        """Get cache entry with multi-layer validation"""
        
        cache_key = cache_request.cache_key
        
        # Layer 1: Exact hash match
        if cache_key not in self.cache_data:
            return None
        
        cached_entry = self.cache_data[cache_key]
        
        # Layer 2: Temporal validity check
        if cached_entry.is_expired(max_age_hours=24):
            print(f"   ⏰ Cache entry expired, removing")
            del self.cache_data[cache_key]
            return None
        
        # Layer 3: Semantic validation
        if not self._validate_semantic_match(cache_request, cached_entry):
            print(f"   🔍 Semantic mismatch detected")
            self.stats.false_hits_prevented += 1
            return None
        
        # Layer 4: Context compatibility check
        if not self._check_context_compatibility(cache_request.context, cached_entry.context):
            print(f"   📋 Context incompatibility detected")
            self.stats.false_hits_prevented += 1
            return None
        
        return cached_entry
    
    def _validate_semantic_match(self, request: CacheRequest, cached_entry: CacheEntry) -> bool:
        """Validate semantic compatibility"""
        
        similarity = self.semantic_extractor.calculate_semantic_similarity(
            request.context, cached_entry.context
        )
        
        # High similarity threshold for cache hits
        return similarity >= 0.95
    
    def _check_context_compatibility(self, context1: str, context2: str) -> bool:
        """Check if contexts are compatible for caching"""
        
        # Extract key requirements from both contexts
        sem1 = self.semantic_extractor.extract_semantics(context1)
        sem2 = self.semantic_extractor.extract_semantics(context2)
        
        # Critical categories that must match exactly
        critical_categories = ['languages', 'test_types']
        
        for category in critical_categories:
            set1 = set(sem1.get(category, []))
            set2 = set(sem2.get(category, []))
            
            if set1 != set2:
                return False
        
        return True
    
    def _store_with_validation(self, cache_key: str, response: str, context: str, 
                              llm_params: Dict[str, Any], metadata: Dict[str, Any], 
                              document_content: str):
        """Store response with size and collision checks"""
        
        # Check cache size limits before storing
        self._enforce_cache_limits()
        
        # Create cache entry
        semantic_fingerprint = self.semantic_extractor.extract_semantics(context)
        document_fingerprint = self._create_document_fingerprint(document_content, metadata)
        
        cache_entry = CacheEntry(
            response=response,
            context=context,
            llm_params=llm_params,
            metadata=metadata,
            timestamp=datetime.now(),
            access_count=1,
            semantic_fingerprint=semantic_fingerprint,
            document_fingerprint=document_fingerprint,
            cache_key=cache_key
        )
        
        # Store in cache
        self.cache_data[cache_key] = cache_entry
        
        # Update statistics
        self._update_cache_stats()
        
        print(f"💾 CACHED: Stored new response")
        print(f"   Key: {cache_key[:12]}...")
        print(f"   Size: {len(response)} chars")
        print(f"   Total entries: {len(self.cache_data)}")
        
        # Save to disk
        self._save_cache()
    
    def _enforce_cache_limits(self):
        """Enforce cache size and entry limits"""
        
        # Check entry count limit
        while len(self.cache_data) >= self.max_entries:
            self._evict_lru_entry()
        
        # Check memory size limit
        while self._get_cache_size_mb() >= self.max_size_mb:
            self._evict_largest_entry()
    
    def _evict_lru_entry(self):
        """Evict least recently used entry"""
        if self.cache_data:
            # OrderedDict maintains insertion order, oldest first
            oldest_key = next(iter(self.cache_data))
            del self.cache_data[oldest_key]
            self.stats.entries_evicted += 1
            print(f"   🗑️ Evicted LRU entry: {oldest_key[:8]}...")
    
    def _evict_largest_entry(self):
        """Evict largest entry by size"""
        if not self.cache_data:
            return
        
        largest_key = max(self.cache_data.keys(), 
                         key=lambda k: self.cache_data[k].get_size_bytes())
        del self.cache_data[largest_key]
        self.stats.entries_evicted += 1
        print(f"   🗑️ Evicted largest entry: {largest_key[:8]}...")
    
    def _get_cache_size_mb(self) -> float:
        """Calculate total cache size in MB"""
        total_bytes = sum(entry.get_size_bytes() for entry in self.cache_data.values())
        return total_bytes / (1024 * 1024)
    
    def _update_access_stats(self, cache_key: str):
        """Update access statistics for cache entry"""
        if cache_key in self.cache_data:
            self.cache_data[cache_key].access_count += 1
            # Move to end (most recently used)
            self.cache_data.move_to_end(cache_key)
    
    def _update_cache_stats(self):
        """Update cache statistics"""
        self.stats.total_size_mb = self._get_cache_size_mb()
    
    def _load_cache(self):
        """Load cache from disk"""
        try:
            if os.path.exists(self.cache_file):
                with open(self.cache_file, 'rb') as f:
                    data = pickle.load(f)
                    self.cache_data = data.get('cache_data', OrderedDict())
                    self.stats = data.get('stats', CacheStats())
                print(f"📦 Loaded cache: {len(self.cache_data)} entries")
            else:
                os.makedirs(self.cache_dir, exist_ok=True)
        except Exception as e:
            print(f"⚠️ Cache load error: {e}")
            self.cache_data = OrderedDict()
            self.stats = CacheStats()
    
    def _save_cache(self):
        """Save cache to disk"""
        try:
            os.makedirs(self.cache_dir, exist_ok=True)
            with open(self.cache_file, 'wb') as f:
                data = {
                    'cache_data': self.cache_data,
                    'stats': self.stats
                }
                pickle.dump(data, f)
        except Exception as e:
            print(f"⚠️ Cache save error: {e}")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache performance statistics"""
        return {
            'total_requests': self.stats.total_requests,
            'cache_hits': self.stats.cache_hits,
            'cache_misses': self.stats.cache_misses,
            'hit_rate': f"{self.stats.hit_rate:.2%}",
            'false_hits_prevented': self.stats.false_hits_prevented,
            'entries_evicted': self.stats.entries_evicted,
            'current_entries': len(self.cache_data),
            'current_size_mb': f"{self.stats.total_size_mb:.2f}MB",
            'max_entries': self.max_entries,
            'max_size_mb': f"{self.max_size_mb}MB"
        }
    
    def clear_cache(self):
        """Clear all cache entries"""
        with self.cache_lock:
            self.cache_data.clear()
            self.stats = CacheStats()
            self._save_cache()
            print("🗑️ Cache cleared")

# Global instance
enterprise_cache = EnterpriseSmartCache()