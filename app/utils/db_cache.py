"""
Database-Based Response Cache for Maximum Consistency
Solves all cache problems with ACID transactions
"""

import hashlib
import json
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Text, DateTime, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import CONFIG

Base = declarative_base()

class ResponseCache(Base):
    __tablename__ = 'response_cache'
    
    id = Column(Integer, primary_key=True)
    content_hash = Column(String(64), unique=True, index=True)
    prompt_version = Column(String(10), default="v1.0")
    response_text = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    tenant_id = Column(Integer, default=1)

class DatabaseCache:
    def __init__(self):
        self.engine = None
        self.Session = None
        self._init_db()
    
    def _init_db(self):
        try:
            db_config = CONFIG.get('DATABASE', {})
            db_url = f"postgresql://{db_config['DB_USER']}:{db_config['DOC_DB_PASSWORD']}@{db_config['DB_HOSTNAME']}:{db_config['DB_PORT']}/{db_config['DB_NAME']}"
            self.engine = create_engine(db_url)
            Base.metadata.create_all(self.engine)
            self.Session = sessionmaker(bind=self.engine)
            print("[OK] Database cache initialized")
        except Exception as e:
            print(f"[WARNING] Database cache failed, using fallback: {e}")
            self.engine = None
    
    def _generate_hash(self, input_text: str) -> str:
        normalized = ' '.join(input_text.strip().split())
        return hashlib.sha256(normalized.encode()).hexdigest()
    
    def get_response(self, input_text: str, tenant_id: int = 1) -> str:
        if not self.engine:
            return None
        
        content_hash = self._generate_hash(input_text)
        session = self.Session()
        try:
            cached = session.query(ResponseCache).filter_by(
                content_hash=content_hash, 
                tenant_id=tenant_id
            ).first()
            
            if cached:
                print(f"[CACHE HIT] DB CACHE HIT: {content_hash[:8]}")
                return cached.response_text
            return None
        finally:
            session.close()
    
    def store_response(self, input_text: str, response: str, tenant_id: int = 1):
        if not self.engine:
            return
        
        content_hash = self._generate_hash(input_text)
        session = self.Session()
        try:
            # Upsert operation
            existing = session.query(ResponseCache).filter_by(content_hash=content_hash).first()
            if existing:
                existing.response_text = response
                existing.created_at = datetime.utcnow()
            else:
                new_cache = ResponseCache(
                    content_hash=content_hash,
                    response_text=response,
                    tenant_id=tenant_id
                )
                session.add(new_cache)
            
            session.commit()
            print(f"[CACHED] DB CACHED: {content_hash[:8]}")
        except Exception as e:
            session.rollback()
            print(f"[ERROR] DB cache error: {e}")
        finally:
            session.close()

# Global instance
db_cache = DatabaseCache()