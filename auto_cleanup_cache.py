#!/usr/bin/env python3
"""
Auto Cache Cleanup - Add expiration to cache system
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.utils.response_cache import response_cache
from datetime import datetime, timedelta

def cleanup_expired_cache(days=30):
    """Remove cache entries older than specified days"""
    cutoff_date = datetime.now() - timedelta(days=days)
    original_count = len(response_cache.cache_data)
    
    # Filter out expired entries
    active_cache = {}
    for hash_key, entry in response_cache.cache_data.items():
        entry_date = datetime.fromisoformat(entry['timestamp'])
        if entry_date > cutoff_date:
            active_cache[hash_key] = entry
    
    response_cache.cache_data = active_cache
    response_cache._save_cache()
    
    removed = original_count - len(active_cache)
    print(f"🗑️ Removed {removed} expired entries (>{days} days)")
    print(f"📊 Active entries: {len(active_cache)}")

if __name__ == "__main__":
    cleanup_expired_cache(30)  # Default 30 days