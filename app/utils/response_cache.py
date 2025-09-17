"""
Response Cache System for Guaranteed Consistency
"""

import hashlib
import json
import os
import pickle
from datetime import datetime
from typing import Optional, Dict, Any

class ResponseCache:
    def __init__(self, cache_dir: str = "cache"):
        self.cache_dir = cache_dir
        self.cache_file = os.path.join(cache_dir, "response_cache.pkl")
        self.cache_data = {}
        self._load_cache()
        
    def _ensure_cache_dir(self):
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
            
    def _generate_hash(self, input_text: str) -> str:
        normalized = ' '.join(input_text.strip().split())
        return hashlib.sha256(normalized.encode()).hexdigest()
    
    def _load_cache(self):
        try:
            if os.path.exists(self.cache_file):
                # Check file size before loading
                file_size = os.path.getsize(self.cache_file)
                if file_size > 100 * 1024 * 1024:  # 100MB limit
                    print(f"⚠️ Cache file too large ({file_size/1024/1024:.1f}MB), creating backup")
                    backup_file = self.cache_file + ".backup"
                    os.rename(self.cache_file, backup_file)
                    self.cache_data = {}
                    return
                
                with open(self.cache_file, 'rb') as f:
                    self.cache_data = pickle.load(f)
                print(f"📦 Loaded {len(self.cache_data)} cached responses")
            else:
                self.cache_data = {}
                print("📦 Starting with empty cache")
        except Exception as e:
            print(f"⚠️ Cache load error: {e}")
            # Create backup of corrupted file
            if os.path.exists(self.cache_file):
                backup_file = self.cache_file + ".corrupted"
                try:
                    os.rename(self.cache_file, backup_file)
                    print(f"📁 Corrupted cache backed up to {backup_file}")
                except:
                    pass
            self.cache_data = {}
    
    def _save_cache(self):
        try:
            self._ensure_cache_dir()
            # Auto-cleanup if cache gets too large
            if len(self.cache_data) > 1000:
                self._cleanup_old_entries()
            
            # Atomic write to prevent corruption
            temp_file = self.cache_file + ".tmp"
            with open(temp_file, 'wb') as f:
                pickle.dump(self.cache_data, f)
            os.replace(temp_file, self.cache_file)
            print(f"💾 Saved cache with {len(self.cache_data)} entries")
        except Exception as e:
            print(f"⚠️ Cache save error: {e}")
            # Clean up temp file if it exists
            temp_file = self.cache_file + ".tmp"
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except:
                    pass
    
    def get_response(self, input_text: str) -> Optional[str]:
        input_hash = self._generate_hash(input_text)
        
        if input_hash in self.cache_data:
            cached_entry = self.cache_data[input_hash]
            print(f"🎯 CACHE HIT: Using cached response (hash: {input_hash[:8]})")
            return cached_entry['response']
        
        print(f"🔍 CACHE MISS: No cached response found (hash: {input_hash[:8]})")
        return None
    
    def store_response(self, input_text: str, response: str):
        input_hash = self._generate_hash(input_text)
        
        self.cache_data[input_hash] = {
            'response': response,
            'timestamp': datetime.now().isoformat(),
            'input_preview': input_text[:100] + "..." if len(input_text) > 100 else input_text
        }
        
        print(f"💾 CACHED: Stored response (hash: {input_hash[:8]})")
        self._save_cache()
    
    def clear_cache(self):
        self.cache_data = {}
        if os.path.exists(self.cache_file):
            os.remove(self.cache_file)
        print("🗑️ Cache cleared")
    
    def _cleanup_old_entries(self, max_entries=500):
        """Remove oldest entries when cache gets too large"""
        if len(self.cache_data) <= max_entries:
            return
        
        # Sort by timestamp and keep newest entries
        sorted_entries = sorted(
            self.cache_data.items(),
            key=lambda x: x[1]['timestamp'],
            reverse=True
        )
        
        # Keep only the newest entries
        self.cache_data = dict(sorted_entries[:max_entries])
        print(f"🧹 Cleaned cache: kept {len(self.cache_data)} newest entries")
    
    def get_cache_stats(self):
        """Get cache statistics for monitoring"""
        total_entries = len(self.cache_data)
        total_size = 0
        oldest_entry = None
        newest_entry = None
        
        for entry in self.cache_data.values():
            total_size += len(entry['response'])
            timestamp = entry['timestamp']
            if oldest_entry is None or timestamp < oldest_entry:
                oldest_entry = timestamp
            if newest_entry is None or timestamp > newest_entry:
                newest_entry = timestamp
        
        return {
            'total_entries': total_entries,
            'total_size_mb': total_size / (1024 * 1024),
            'oldest_entry': oldest_entry,
            'newest_entry': newest_entry,
            'file_exists': os.path.exists(self.cache_file),
            'file_size_mb': os.path.getsize(self.cache_file) / (1024 * 1024) if os.path.exists(self.cache_file) else 0
        }

response_cache = ResponseCache()