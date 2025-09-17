#!/usr/bin/env python3
"""
Cache Viewer Script
View cache contents and statistics
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.utils.response_cache import response_cache
import json
from datetime import datetime

def view_cache():
    """View cache contents and statistics"""
    print("🔍 CACHE VIEWER")
    print("="*50)
    
    # Get cache statistics
    total_entries = len(response_cache.cache_data)
    print(f"📊 Total Cache Entries: {total_entries}")
    
    if total_entries == 0:
        print("❌ Cache is empty")
        return
    
    # Calculate total size
    total_size = 0
    for hash_key, entry in response_cache.cache_data.items():
        total_size += len(str(entry['response']))
    
    print(f"💾 Total Response Size: {total_size:,} characters")
    print(f"📁 Cache File: {response_cache.cache_file}")
    
    # Show recent entries
    print("\n🕒 RECENT CACHE ENTRIES:")
    print("-" * 50)
    
    sorted_entries = sorted(
        response_cache.cache_data.items(),
        key=lambda x: x[1]['timestamp'],
        reverse=True
    )
    
    for i, (hash_key, entry) in enumerate(sorted_entries[:5]):
        timestamp = entry['timestamp']
        preview = entry['input_preview']
        response_len = len(entry['response'])
        
        print(f"\n{i+1}. Hash: {hash_key[:12]}...")
        print(f"   Time: {timestamp}")
        print(f"   Input: {preview}")
        print(f"   Response: {response_len:,} chars")
    
    if total_entries > 5:
        print(f"\n... and {total_entries - 5} more entries")

def search_cache(search_term):
    """Search cache by input preview"""
    print(f"🔍 SEARCHING CACHE FOR: '{search_term}'")
    print("="*50)
    
    found = 0
    for hash_key, entry in response_cache.cache_data.items():
        if search_term.lower() in entry['input_preview'].lower():
            found += 1
            print(f"\n✅ FOUND #{found}")
            print(f"Hash: {hash_key[:12]}...")
            print(f"Time: {entry['timestamp']}")
            print(f"Input: {entry['input_preview']}")
            print(f"Response: {len(entry['response']):,} chars")
    
    if found == 0:
        print("❌ No matching entries found")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        search_cache(sys.argv[1])
    else:
        view_cache()