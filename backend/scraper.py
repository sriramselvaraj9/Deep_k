import requests
from bs4 import BeautifulSoup
import logging
from urllib.parse import urlparse
from fastapi import HTTPException

logger = logging.getLogger(__name__)

def validate_recipe_url(url: str) -> bool:
    """Validate if URL is a valid recipe blog URL"""
    recipe_domains = ['allrecipes.com', 'foodnetwork.com', 'delish.com', 'food52.com', 
                     'tasty.co', 'bbcgoodfood.com', 'seriouseats.com', 'simplyrecipes.com',
                     'epicurious.com', 'budgetbytes.com', 'bing.com', 'cookpad.com']
    
    parsed = urlparse(url.lower())
    domain = parsed.netloc.replace('www.', '')
    
    return any(recipe_domain in domain for recipe_domain in recipe_domains)

def scrape_recipe_url(url: str) -> str:
    """Scrape recipe content from a URL"""
    try:
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        # Multiple user agents to try
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0'
        ]
        
        headers = {
            'User-Agent': user_agents[0],
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        
        # Handle different status codes
        if response.status_code == 403:
            logger.warning(f"URL {url} returned 403 Forbidden - website may block scrapers")
            raise HTTPException(status_code=403, detail="Website blocked the request (403 Forbidden). This website may not allow automated scraping.")
        elif response.status_code == 404:
            raise HTTPException(status_code=404, detail="Recipe URL not found (404)")
        elif response.status_code >= 400:
            logger.error(f"HTTP error {response.status_code} for {url}")
            raise HTTPException(status_code=response.status_code, detail=f"HTTP error {response.status_code}")
        
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove scripts and styles
        for script in soup(['script', 'style']):
            script.decompose()
        
        # Get text content
        text = soup.get_text(separator='\n', strip=True)
        
        if len(text) < 100:
            logger.warning("Scraped content too short, may not be a recipe page")
            raise ValueError("Scraped content too short - URL may not be a valid recipe page")
        
        logger.info(f"Successfully scraped {len(text)} characters from {url}")
        return text
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error scraping URL {url}: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Failed to scrape recipe: {str(e)}")
