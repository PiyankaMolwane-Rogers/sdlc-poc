"""
Response Cache System for Guaranteed Consistency
"""

import hashlib
import json
import os
import pickle
import threading
from datetime import datetime
from typing import Optional

from app.file_lock import FileLock

class ResponseCache:
    """
    A thread-safe and process-safe response cache.
    - Uses threading.RLock for intra-process thread safety.
    - Uses FileLock for inter-process safety.
    """
    def __init__(self, cache_dir: str = "cache"):
        self.cache_dir = cache_dir
        self.cache_file = os.path.join(cache_dir, "response_cache.pkl")
        self.lock_file = os.path.join(cache_dir, "response_cache.lock")
        # RLock is used to prevent deadlocks if a thread needs to acquire the lock multiple times
        self.thread_lock = threading.RLock()
        self.cache_data = {}
        self._load_cache()

    def _ensure_cache_dir(self):
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
            
    def _generate_hash(self, input_text: str) -> str:
        normalized = ' '.join(input_text.strip().split())
        return hashlib.sha256(normalized.encode()).hexdigest()

    def _load_from_disk(self):
        """
        Private method to load data from the pickle file.
        Assumes that a file lock is already held by the calling function.
        """
        try:
            if os.path.exists(self.cache_file):
                with open(self.cache_file, 'rb') as f:
                    self.cache_data = pickle.load(f)
                print(f"📦 Loaded {len(self.cache_data)} cached responses from disk")
            else:
                self.cache_data = {}
                print("📦 Starting with empty cache (file not found)")
        except (EOFError, pickle.UnpicklingError) as e:
            print(f"⚠️ Cache file '{self.cache_file}' is corrupted or empty: {e}. Starting fresh.")
            if os.path.exists(self.cache_file):
                backup_file = self.cache_file + f".corrupted_{int(datetime.now().timestamp())}"
                try:
                    os.rename(self.cache_file, backup_file)
                    print(f"📁 Corrupted cache backed up to {backup_file}")
                except OSError as backup_error:
                    print(f"❌ Failed to backup corrupted cache: {backup_error}")
            self.cache_data = {}
        except Exception as e:
            print(f"⚠️ An unexpected error occurred during cache load from disk: {e}")
            self.cache_data = {}

    def _save_to_disk(self):
        """
        Private method to save the current in-memory cache to the pickle file.
        Assumes that both a thread lock and a file lock are already held.
        """
        try:
            self._ensure_cache_dir()
            temp_file = self.cache_file + ".tmp"
            with open(temp_file, 'wb') as f:
                pickle.dump(self.cache_data, f)
            os.replace(temp_file, self.cache_file)
            print(f"💾 Saved cache with {len(self.cache_data)} entries to disk")
        except Exception as e:
            print(f"⚠️ Cache save error: {e}")
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except OSError:
                    pass

    def _load_cache(self):
        """
        Public method to load the cache, protected by locks.
        """
        with self.thread_lock:
            with FileLock(self.lock_file):
                self._load_from_disk()

    def get_response(self, input_text: str) -> Optional[str]:
        input_hash = self._generate_hash(input_text)
        
        with self.thread_lock:
            cached_entry = self.cache_data.get(input_hash)

        if cached_entry:
            print(f"🎯 CACHE HIT: Using cached response (hash: {input_hash[:8]})")
            return cached_entry['response']
        
        print(f"🔍 CACHE MISS: No cached response found (hash: {input_hash[:8]})")
        return None

    def store_response(self, input_text: str, response: str):
        """
        Atomically updates the in-memory cache and saves it to disk.
        This method is both thread-safe and process-safe and avoids deadlocks.
        """
        input_hash = self._generate_hash(input_text)
        new_entry = {
            'response': response,
            'timestamp': datetime.now().isoformat(),
            'input_preview': input_text[:100] + "..." if len(input_text) > 100 else input_text
        }

        with self.thread_lock:
            # First, update the in-memory cache for the current process
            self.cache_data[input_hash] = new_entry
            print(f"💾 CACHED (in-memory): Stored response (hash: {input_hash[:8]})")

            # Now, acquire a file lock to safely write the entire cache to disk
            with FileLock(self.lock_file, timeout=60) as lock:
                if not lock:
                    print("❌ CRITICAL: Could not acquire file lock to save cache. Skipping disk write.")
                    return
                
                # Re-load from disk to merge changes from other processes,
                # but keep our new entry if it's not on disk yet.
                current_disk_data = self.cache_data.copy() # Keep our new data
                self._load_from_disk() # Load data from other processes
                self.cache_data.update(current_disk_data) # Merge our data back in

                # Save the merged data
                self._save_to_disk()

    def clear_cache(self):
        self.cache_data = {}
        if os.path.exists(self.cache_file):
            os.remove(self.cache_file)
        print("🗑️ Cache cleared")
    
    def _cleanup_old_entries(self, max_entries=800):
        """
        Removes the oldest entries from the cache if it exceeds max_entries.
        Assumes a lock is held by the caller.
        """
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