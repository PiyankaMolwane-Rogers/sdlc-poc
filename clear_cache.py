#!/usr/bin/env python3
"""
Cache Management Script
Clear cache to test fresh responses
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.utils.response_cache import response_cache

def clear_cache():
    """Clear all cached responses"""
    print("🗑️ CLEARING RESPONSE CACHE")
    print("="*40)
    
    stats = response_cache.get_cache_stats()
    print(f"Current cache entries: {stats['total_entries']}")
    
    response_cache.clear_cache()
    
    print("✅ Cache cleared successfully")
    print("Next API calls will generate fresh responses")
    print("="*40)

if __name__ == "__main__":
    clear_cache()