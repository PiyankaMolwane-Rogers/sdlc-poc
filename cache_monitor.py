#!/usr/bin/env python3
"""
Cache Health Monitor
Monitors cache system health and prevents issues
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.utils.response_cache import response_cache

def check_cache_health():
    """Check cache system health"""
    print("🔍 CACHE HEALTH CHECK")
    print("="*40)
    
    try:
        stats = response_cache.get_cache_stats()
        
        # Check file size
        if stats['file_size_mb'] > 50:
            print(f"⚠️ WARNING: Cache file large ({stats['file_size_mb']:.1f}MB)")
        
        # Check entry count
        if stats['total_entries'] > 500:
            print(f"⚠️ WARNING: Many cache entries ({stats['total_entries']})")
        
        # Check if file exists
        if not stats['file_exists']:
            print("ℹ️ INFO: No cache file (normal for first run)")
        
        print(f"📊 Entries: {stats['total_entries']}")
        print(f"💾 Size: {stats['file_size_mb']:.1f}MB")
        print(f"📅 Oldest: {stats['oldest_entry']}")
        print(f"📅 Newest: {stats['newest_entry']}")
        
        # Auto-fix if needed
        if stats['total_entries'] > 1000:
            print("🔧 Auto-cleaning large cache...")
            response_cache._cleanup_old_entries(500)
            print("✅ Cache cleaned")
        
        return True
        
    except Exception as e:
        print(f"❌ Cache health check failed: {e}")
        return False

if __name__ == "__main__":
    check_cache_health()