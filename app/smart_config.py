"""
Smart Configuration Manager for MGMT AI SDLC
Provides adaptive limits based on system resources, tenant configuration, and file characteristics
Compatible with Node.js API and Angular frontend expectations
"""

import psutil
import os
import time
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

class SmartConfigManager:
    def __init__(self):
        self.performance_history = {}
        self.last_system_check = 0
        self.cached_limits = None
        self.cache_duration = 30  # Cache for 30 seconds
        
        # Node.js API timeout constraints (must respect these)
        self.NODEJS_MAX_TIMEOUT = 240  # Node.js has 4-minute timeout
        self.ANGULAR_UPLOAD_LIMIT = 100 * 1024 * 1024  # Angular file upload limit
        
    def get_file_type(self, file_path_or_url: str) -> str:
        """Detect file type from path or URL"""
        if not file_path_or_url:
            return 'text'
        
        file_path = file_path_or_url.lower()
        if any(ext in file_path for ext in ['.pdf']):
            return 'pdf'
        elif any(ext in file_path for ext in ['.xlsx', '.xls']):
            return 'excel'
        elif any(ext in file_path for ext in ['.docx', '.doc']):
            return 'word'
        else:
            return 'text'
    
    def get_system_resources(self) -> Dict[str, float]:
        """Get current system resource usage"""
        try:
            return {
                'memory_percent': psutil.virtual_memory().percent,
                'cpu_percent': psutil.cpu_percent(interval=0.1),
                'disk_percent': psutil.disk_usage('/').percent if os.name != 'nt' else psutil.disk_usage('C:').percent,
                'available_memory_gb': psutil.virtual_memory().available / (1024**3)
            }
        except Exception as e:
            print(f"Error getting system resources: {e}")
            return {
                'memory_percent': 50.0,
                'cpu_percent': 50.0, 
                'disk_percent': 50.0,
                'available_memory_gb': 4.0
            }
    
    def get_tenant_tier(self, tenant_id: int) -> str:
        """Get tenant tier from configuration"""
        if tenant_id >= 100:
            return 'enterprise'
        elif tenant_id >= 10:
            return 'premium'
        else:
            return 'standard'
    
    def calculate_dynamic_limits(self, 
                                tenant_id: int = 1,
                                file_type: str = 'text',
                                processing_mode: str = 'auto',
                                file_size: int = 0,
                                text_length: int = 0) -> Dict[str, Any]:
        """Calculate smart limits based on current conditions"""
        
        # Get current system state
        resources = self.get_system_resources()
        tenant_tier = self.get_tenant_tier(tenant_id)
        
        # Base limits by file type
        base_limits = {
            'pdf': {
                'max_size': 80 * 1024 * 1024,
                'chunk_size': 3 * 1024 * 1024,
                'base_timeout': 20
            },
            'excel': {
                'max_size': 30 * 1024 * 1024,
                'chunk_size': 1 * 1024 * 1024,
                'base_timeout': 30
            },
            'word': {
                'max_size': 60 * 1024 * 1024,
                'chunk_size': 4 * 1024 * 1024,
                'base_timeout': 15
            },
            'text': {
                'max_size': 150 * 1024 * 1024,
                'chunk_size': 8 * 1024 * 1024,
                'base_timeout': 8
            }
        }
        
        base = base_limits.get(file_type, base_limits['text'])
        
        # Tenant-based multipliers
        tenant_multipliers = {
            'standard': {'size': 1.0, 'timeout': 1.0},
            'premium': {'size': 2.0, 'timeout': 1.5},
            'enterprise': {'size': 4.0, 'timeout': 2.0}
        }
        
        multiplier = tenant_multipliers.get(tenant_tier, tenant_multipliers['standard'])
        
        # System resource adjustments
        memory_factor = 1.0
        if resources['memory_percent'] > 85:
            memory_factor = 0.5
        elif resources['memory_percent'] < 40:
            memory_factor = 1.5
        
        # Processing mode adjustments
        mode_factor = 1.0
        if processing_mode == 'light_mode':
            mode_factor = 2.0
        elif processing_mode == 'chunked':
            mode_factor = 1.5
        
        # Calculate final limits
        max_file_size = int(base['max_size'] * multiplier['size'] * memory_factor * mode_factor)
        chunk_size = int(base['chunk_size'] * memory_factor)
        
        # Calculate smart timeout
        if file_size > 0:
            size_mb = file_size / (1024 * 1024)
            calculated_timeout = int(size_mb * base['base_timeout'] * multiplier['timeout'])
        else:
            calculated_timeout = 180
        
        # Apply processing mode timeout adjustments
        if processing_mode == 'light_mode':
            calculated_timeout = int(calculated_timeout * 0.7)
        
        # Smart light mode decision - Updated threshold to 10MB
        should_use_light_mode = (
            file_size > 10 * 1024 * 1024 or  # 10MB threshold
            text_length > 8000 or
            resources['memory_percent'] > 85 or  # Increased from 70% to 85% for more consistent behavior
            (text_length > 6000 and file_size == 0)
        )
        
        # Ensure we don't exceed Node.js timeout limits
        nodejs_buffer = 45 if should_use_light_mode else 30
        final_timeout = min(calculated_timeout, self.NODEJS_MAX_TIMEOUT - nodejs_buffer)
        final_timeout = max(final_timeout, 90)
        
        # Apply light mode optimizations
        if should_use_light_mode:
            final_timeout = max(int(final_timeout * 0.75), 120)
            max_file_size = int(max_file_size * 1.5)
        
        # Ensure file size doesn't exceed Angular upload limits
        max_file_size = min(max_file_size, self.ANGULAR_UPLOAD_LIMIT)
        
        # Add performance-based timeout adjustment
        if hasattr(self, 'performance_history'):
            key = f"{tenant_id}_{file_size // (1024*1024) if file_size > 0 else 'text'}"
            if key in self.performance_history:
                recent_times = [p['processing_time'] for p in self.performance_history[key][-3:] if p['success']]
                if recent_times:
                    avg_time = sum(recent_times) / len(recent_times)
                    historical_timeout = int(avg_time * 1.2)
                    final_timeout = max(final_timeout, historical_timeout)
        
        return {
            'max_file_size': max_file_size,
            'chunk_size': chunk_size,
            'timeout': final_timeout,
            'processing_mode': 'light_mode' if should_use_light_mode else 'standard',
            'tenant_tier': tenant_tier,
            'system_load': resources['memory_percent'],
            'recommended_mode': 'light_mode' if should_use_light_mode else 'standard',
            'nodejs_compatible': True,
            'angular_compatible': True,
            'timeout_calculation': {
                'base_timeout': calculated_timeout,
                'light_mode_applied': should_use_light_mode,
                'nodejs_buffer': nodejs_buffer,
                'final_timeout': final_timeout
            }
        }
    
    def get_smart_limits(self, 
                        tenant_id: int = 1,
                        file_path: str = '',
                        processing_mode: str = 'auto',
                        file_size: int = 0,
                        text_length: int = 0) -> Dict[str, Any]:
        """Get smart limits with caching for performance"""
        
        current_time = time.time()
        
        # Use cached limits if recent and conditions haven't changed significantly
        cache_key = f"{tenant_id}_{file_size}_{text_length}_{processing_mode}"
        if (self.cached_limits and 
            current_time - self.last_system_check < self.cache_duration and
            self.cached_limits.get('cache_key') == cache_key):
            return self.cached_limits
        
        # Calculate new limits
        file_type = self.get_file_type(file_path)
        limits = self.calculate_dynamic_limits(
            tenant_id=tenant_id,
            file_type=file_type,
            processing_mode=processing_mode,
            file_size=file_size,
            text_length=text_length
        )
        
        # Cache the results
        limits['cache_key'] = cache_key
        self.cached_limits = limits
        self.last_system_check = current_time
        
        return limits
    
    def record_performance(self, tenant_id: int, file_size: int, processing_time: float, success: bool):
        """Record performance data for future optimization"""
        key = f"{tenant_id}_{file_size // (1024*1024) if file_size > 0 else 'text'}"
        
        if key not in self.performance_history:
            self.performance_history[key] = []
        
        self.performance_history[key].append({
            'timestamp': datetime.now(),
            'processing_time': processing_time,
            'success': success
        })
        
        # Keep only recent history (last 10 entries)
        if len(self.performance_history[key]) > 10:
            self.performance_history[key] = self.performance_history[key][-10:]
    
    def get_health_info(self) -> Dict[str, Any]:
        """Get health information for the health check endpoint"""
        resources = self.get_system_resources()
        current_limits = self.get_smart_limits()
        
        return {
            'current_limits': current_limits,
            'system_resources': resources,
            'performance_history_size': len(self.performance_history),
            'cache_status': 'active' if self.cached_limits else 'empty'
        }

# Global instance
smart_config = SmartConfigManager()