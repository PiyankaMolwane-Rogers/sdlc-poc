"""
URL Fetching Configuration
Centralized configuration for URL fetching behavior
"""

class URLFetchingConfig:
    """Configuration for URL fetching behavior"""
    
    # Enable/disable URL fetching
    ENABLE_URL_FETCHING = True
    
    # Timeout settings
    REQUEST_TIMEOUT = 10  # seconds
    TOTAL_TIMEOUT = 30    # seconds for all URLs
    
    # Content limits
    MAX_CONTENT_SIZE = 50000  # characters per URL
    MAX_URLS_PER_DOCUMENT = 5  # maximum URLs to fetch
    
    # Parallel processing
    MAX_WORKERS = 3  # concurrent URL fetches
    
    # Retry settings
    MAX_RETRIES = 2
    RETRY_DELAY = 1  # seconds
    
    # URL filtering
    ALLOWED_DOMAINS = [
        # Add specific domains if needed
        # 'company.com',
        # 'docs.microsoft.com'
    ]
    
    BLOCKED_DOMAINS = [
        'localhost',
        '127.0.0.1',
        'internal',
        'intranet'
    ]
    
    # Content type handling
    SUPPORTED_CONTENT_TYPES = [
        'text/html',
        'text/plain',
        'application/json',
        'application/xml',
        'application/pdf'
    ]
    
    # SharePoint settings
    SHAREPOINT_AUTH_ENABLED = False
    SHAREPOINT_CLIENT_ID = None
    SHAREPOINT_CLIENT_SECRET = None
    
    # API settings
    API_KEY_HEADERS = {
        # Add API key headers if needed
        # 'X-API-Key': 'your-api-key'
    }
    
    @classmethod
    def get_session_headers(cls):
        """Get HTTP session headers"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        # Add API key headers
        headers.update(cls.API_KEY_HEADERS)
        
        return headers
    
    @classmethod
    def is_domain_allowed(cls, url: str) -> bool:
        """Check if domain is allowed"""
        from urllib.parse import urlparse
        
        try:
            domain = urlparse(url).netloc.lower()
            
            # Check blocked domains
            for blocked in cls.BLOCKED_DOMAINS:
                if blocked in domain:
                    return False
            
            # If allowed domains specified, check them
            if cls.ALLOWED_DOMAINS:
                return any(allowed in domain for allowed in cls.ALLOWED_DOMAINS)
            
            return True
            
        except:
            return False
    
    @classmethod
    def get_config_summary(cls) -> dict:
        """Get configuration summary"""
        return {
            'url_fetching_enabled': cls.ENABLE_URL_FETCHING,
            'max_urls': cls.MAX_URLS_PER_DOCUMENT,
            'max_content_size': cls.MAX_CONTENT_SIZE,
            'timeout': cls.REQUEST_TIMEOUT,
            'max_workers': cls.MAX_WORKERS,
            'sharepoint_auth': cls.SHAREPOINT_AUTH_ENABLED,
            'allowed_domains': len(cls.ALLOWED_DOMAINS),
            'blocked_domains': len(cls.BLOCKED_DOMAINS)
        }