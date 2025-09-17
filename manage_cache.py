#!/usr/bin/env python3
"""
Cache Management Script
Manage cache entries - view, clear, export
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.utils.response_cache import response_cache
import json
import pickle

def export_cache_to_json():
    """Export cache to readable JSON format"""
    output_file = "cache_export.json"
    
    export_data = {}
    for hash_key, entry in response_cache.cache_data.items():
        export_data[hash_key] = {
            'timestamp': entry['timestamp'],
            'input_preview': entry['input_preview'],
            'response': entry['response'][:500] + "..." if len(entry['response']) > 500 else entry['response']
        }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(export_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Cache exported to {output_file}")
    return output_file

def get_cache_size():
    """Get cache file size"""
    try:
        size = os.path.getsize(response_cache.cache_file)
        return f"{size:,} bytes ({size/1024:.1f} KB)"
    except:
        return "File not found"

def clear_old_entries(days=30):
    """Clear entries older than specified days"""
    from datetime import datetime, timedelta
    
    cutoff_date = datetime.now() - timedelta(days=days)
    original_count = len(response_cache.cache_data)
    
    # Filter out old entries
    new_cache = {}
    for hash_key, entry in response_cache.cache_data.items():
        entry_date = datetime.fromisoformat(entry['timestamp'])
        if entry_date > cutoff_date:
            new_cache[hash_key] = entry
    
    response_cache.cache_data = new_cache
    response_cache._save_cache()
    
    removed = original_count - len(new_cache)
    print(f"🗑️ Removed {removed} entries older than {days} days")
    print(f"📊 Remaining entries: {len(new_cache)}")

def main():
    """Main menu"""
    while True:
        print("\n" + "="*50)
        print("🔧 CACHE MANAGEMENT MENU")
        print("="*50)
        print("1. View cache statistics")
        print("2. Export cache to JSON")
        print("3. Clear all cache")
        print("4. Clear old entries (30+ days)")
        print("5. Show cache file info")
        print("6. Exit")
        
        choice = input("\nSelect option (1-6): ").strip()
        
        if choice == "1":
            from view_cache import view_cache
            view_cache()
        
        elif choice == "2":
            export_cache_to_json()
        
        elif choice == "3":
            confirm = input("⚠️ Clear ALL cache? (yes/no): ").lower()
            if confirm == "yes":
                response_cache.clear_cache()
                print("✅ All cache cleared")
        
        elif choice == "4":
            clear_old_entries(30)
        
        elif choice == "5":
            print(f"📁 Cache File: {response_cache.cache_file}")
            print(f"💾 File Size: {get_cache_size()}")
            print(f"📊 Entries: {len(response_cache.cache_data)}")
        
        elif choice == "6":
            break
        
        else:
            print("❌ Invalid option")

if __name__ == "__main__":
    main()