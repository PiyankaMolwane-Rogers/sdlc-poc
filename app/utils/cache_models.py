"""
Cache Models - Data structures for smart caching
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Any, Optional, List

@dataclass
class CacheEntry:
    """Represents a cached response with metadata"""
    response: str
    context: str
    llm_params: Dict[str, Any]
    metadata: Dict[str, Any]
    timestamp: datetime
    access_count: int
    semantic_fingerprint: Dict[str, List[str]]
    document_fingerprint: str
    cache_key: str
    
    def get_size_bytes(self) -> int:
        """Calculate approximate size in bytes"""
        size = len(self.response.encode('utf-8'))
        size += len(self.context.encode('utf-8'))
        size += len(str(self.llm_params).encode('utf-8'))
        size += len(str(self.metadata).encode('utf-8'))
        size += len(str(self.semantic_fingerprint).encode('utf-8'))
        return size
    
    def is_expired(self, max_age_hours: int = 24) -> bool:
        """Check if cache entry is expired"""
        age_hours = (datetime.now() - self.timestamp).total_seconds() / 3600
        return age_hours > max_age_hours

@dataclass
class CacheRequest:
    """Represents a cache lookup request"""
    cache_key: str
    context: str
    llm_params: Dict[str, Any]
    document_content: str
    metadata: Dict[str, Any]
    
    def __post_init__(self):
        self.timestamp = datetime.now()

@dataclass
class DocumentFingerprint:
    """Document identity fingerprint"""
    content_hash: str
    size: int
    filename: str
    file_type: str
    checksum: str
    structure_hash: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'content_hash': self.content_hash,
            'size': self.size,
            'filename': self.filename,
            'file_type': self.file_type,
            'checksum': self.checksum,
            'structure_hash': self.structure_hash
        }

@dataclass
class CacheStats:
    """Cache performance statistics"""
    total_requests: int = 0
    cache_hits: int = 0
    cache_misses: int = 0
    false_hits_prevented: int = 0
    entries_evicted: int = 0
    total_size_mb: float = 0.0
    
    @property
    def hit_rate(self) -> float:
        if self.total_requests == 0:
            return 0.0
        return self.cache_hits / self.total_requests
    
    @property
    def miss_rate(self) -> float:
        return 1.0 - self.hit_rate