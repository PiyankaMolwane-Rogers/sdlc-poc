"""
Universal URL Fetcher - Fetch content from any URL type
Handles: Web URLs, SharePoint, APIs, PDFs, etc.
"""

import re
import requests
import time
from typing import List, Dict, Optional
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
import json
from concurrent.futures import ThreadPoolExecutor, as_completed

class UniversalURLFetcher:
    """Fetch and extract content from any URL type"""
    
    def __init__(self, timeout=10, max_content_size=50000):
        self.timeout = timeout
        self.max_content_size = max_content_size
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.cache = {}
    
    def extract_and_fetch_urls(self, text: str) -> str:
        """Main method: Extract URLs from text and fetch their content"""
        print(f"\n🔍 [URL_FETCHER] Scanning text for URLs...")
        
        # Extract all URLs
        urls = self._extract_urls(text)
        if not urls:
            print("   No URLs found in text")
            return text
        
        print(f"   Found {len(urls)} URLs to fetch")
        
        # Fetch content from all URLs
        enhanced_text = text
        fetched_contents = self._fetch_multiple_urls(urls)
        
        # Append fetched content
        for url, content in fetched_contents.items():
            if content and content != "FAILED":
                enhanced_text += f"\n\n=== Content from {url} ===\n{content}\n"
                print(f"   ✅ Added content from {url} ({len(content)} chars)")
            else:
                print(f"   ❌ Failed to fetch {url}")
        
        print(f"   📄 Enhanced text: {len(enhanced_text)} total chars")
        return enhanced_text
    
    def _extract_urls(self, text: str) -> List[str]:
        """Extract all types of URLs from text"""
        url_patterns = [
            r'https?://[^\s<>"\']+',  # Standard HTTP/HTTPS
            r'ftp://[^\s<>"\']+',     # FTP
            r'www\.[^\s<>"\']+',      # www without protocol
        ]
        
        urls = []
        for pattern in url_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            urls.extend(matches)
        
        # Clean and validate URLs
        cleaned_urls = []
        for url in urls:
            url = url.strip('.,;!?)')  # Remove trailing punctuation
            if url.startswith('www.'):
                url = 'https://' + url
            if self._is_valid_url(url):
                cleaned_urls.append(url)
        
        return list(set(cleaned_urls))  # Remove duplicates
    
    def _is_valid_url(self, url: str) -> bool:
        """Validate URL format"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    def _fetch_multiple_urls(self, urls: List[str]) -> Dict[str, str]:
        """Fetch multiple URLs in parallel"""
        results = {}
        
        # Limit to 5 URLs to avoid overload
        urls = urls[:5]
        
        with ThreadPoolExecutor(max_workers=3) as executor:
            future_to_url = {
                executor.submit(self._fetch_single_url, url): url 
                for url in urls
            }
            
            for future in as_completed(future_to_url, timeout=30):
                url = future_to_url[future]
                try:
                    content = future.result(timeout=10)
                    results[url] = content
                except Exception as e:
                    print(f"   ⚠️ Error fetching {url}: {str(e)}")
                    results[url] = "FAILED"
        
        return results
    
    def _fetch_single_url(self, url: str) -> str:
        """Fetch content from a single URL"""
        # Check cache first
        if url in self.cache:
            return self.cache[url]
        
        try:
            # Determine URL type and fetch accordingly
            if 'sharepoint' in url.lower():
                content = self._fetch_sharepoint(url)
            elif '/api/' in url or url.endswith('.json'):
                content = self._fetch_api(url)
            elif url.endswith('.pdf'):
                content = self._fetch_pdf(url)
            else:
                content = self._fetch_web_page(url)
            
            # Cache result
            self.cache[url] = content
            return content
            
        except Exception as e:
            print(f"   Error fetching {url}: {str(e)}")
            return "FAILED"
    
    def _fetch_web_page(self, url: str) -> str:
        """Fetch and parse HTML web page"""
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        
        # Parse HTML and extract text
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        
        # Extract text content
        text = soup.get_text()
        
        # Clean up text
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        # Limit content size
        if len(text) > self.max_content_size:
            text = text[:self.max_content_size] + "... [content truncated]"
        
        return text
    
    def _fetch_api(self, url: str) -> str:
        """Fetch API response and format as text"""
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        
        try:
            # Try to parse as JSON
            data = response.json()
            # Convert to readable text format
            return json.dumps(data, indent=2)[:self.max_content_size]
        except:
            # Return raw text if not JSON
            return response.text[:self.max_content_size]
    
    def _fetch_sharepoint(self, url: str) -> str:
        """Fetch SharePoint content (basic implementation)"""
        # Note: Full SharePoint integration requires authentication
        try:
            response = self.session.get(url, timeout=self.timeout)
            if response.status_code == 200:
                return self._fetch_web_page(url)
            else:
                return f"SharePoint access requires authentication. Status: {response.status_code}"
        except:
            return "SharePoint content requires authentication setup"
    
    def _fetch_pdf(self, url: str) -> str:
        """Fetch PDF content (placeholder - requires PyMuPDF)"""
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            # Save temporarily and extract text
            import tempfile
            import fitz  # PyMuPDF
            
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp_file:
                tmp_file.write(response.content)
                tmp_file.flush()
                
                # Extract text from PDF
                doc = fitz.open(tmp_file.name)
                text = ""
                for page in doc:
                    text += page.get_text()
                doc.close()
                
                return text[:self.max_content_size]
                
        except ImportError:
            return "PDF extraction requires PyMuPDF library"
        except Exception as e:
            return f"PDF extraction failed: {str(e)}"