"""
Cache Administration - Monitoring and management utilities
"""

from flask import Blueprint, jsonify, request
from .enterprise_smart_cache import enterprise_cache

cache_admin_bp = Blueprint('cache_admin', __name__)

@cache_admin_bp.route('/cache/stats', methods=['GET'])
def get_cache_stats():
    """Get cache performance statistics"""
    try:
        stats = enterprise_cache.get_cache_stats()
        return jsonify({
            'status': 'success',
            'data': stats
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@cache_admin_bp.route('/cache/clear', methods=['POST'])
def clear_cache():
    """Clear all cache entries"""
    try:
        enterprise_cache.clear_cache()
        return jsonify({
            'status': 'success',
            'message': 'Cache cleared successfully'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@cache_admin_bp.route('/cache/health', methods=['GET'])
def cache_health():
    """Check cache system health"""
    try:
        stats = enterprise_cache.get_cache_stats()
        
        health_status = 'healthy'
        issues = []
        
        # Check for potential issues
        if stats['hit_rate'] == '0.00%' and stats['total_requests'] > 10:
            health_status = 'warning'
            issues.append('Very low cache hit rate')
        
        if stats['entries_evicted'] > stats['cache_hits']:
            health_status = 'warning'
            issues.append('High eviction rate')
        
        if 'MB' in stats['current_size_mb'] and float(stats['current_size_mb'].replace('MB', '')) > 400:
            health_status = 'warning'
            issues.append('Cache size approaching limit')
        
        return jsonify({
            'status': 'success',
            'health': health_status,
            'issues': issues,
            'stats': stats
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'health': 'unhealthy',
            'message': str(e)
        }), 500