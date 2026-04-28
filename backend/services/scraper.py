import requests
from bs4 import BeautifulSoup
import re
from typing import List, Dict, Optional

class ReviewScraper:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
        }

    def scrape_amazon(self, url: str) -> Dict:
        """Basic scraper for Amazon product reviews."""
        try:
            # Note: Production scale scraping requires proxies or APIs like BrightData.
            # This is a basic implementation for demonstration.
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            # Extract product title
            title_element = soup.find(id='productTitle')
            product_title = title_element.get_text(strip=True) if title_element else "Unknown Product"
            
            # Extract reviews (Simplified logic, Amazon DOM changes frequently)
            reviews = []
            review_elements = soup.find_all('div', {'data-hook': 'review'})
            
            for element in review_elements:
                text_el = element.find('span', {'data-hook': 'review-body'})
                rating_el = element.find('i', {'data-hook': 'review-star-rating'})
                
                if text_el:
                    review_text = text_el.get_text(strip=True)
                    rating = 0
                    if rating_el:
                        # Extract number from "4.0 out of 5 stars"
                        rating_match = re.search(r'(\d+\.?\d*)', rating_el.get_text())
                        if rating_match:
                            rating = float(rating_match.group(1))
                    
                    reviews.append({
                        "text": review_text,
                        "rating": rating
                    })
                    
            # Check for CAPTCHA or bot-blocking
            if "api-services-support@amazon.com" in response.text or "captcha" in response.text.lower():
                return {
                    "product_name": "Blocked by Amazon",
                    "reviews": [],
                    "status": "error",
                    "message": "Amazon blocked the automated request with a CAPTCHA. Please copy and paste the reviews into the manual text box instead."
                }
                
            # Fallback if standard hooks are missing (e.g. DOM change)
            if not reviews:
                paragraphs = soup.find_all('p')
                boilerplate = [
                    "product star ratings", 
                    "calculate the overall star rating",
                    "simple average", 
                    "how recent a review is",
                    "amazon customer", "helpful report"
                ]
                
                for p in paragraphs:
                    text = p.get_text(strip=True)
                    text_lower = text.lower()
                    
                    # Only grab substantial text that isn't Amazon's default rating explanation
                    if len(text) > 40 and not any(bp in text_lower for bp in boilerplate): 
                        reviews.append({"text": text, "rating": 0})
                        if len(reviews) >= 15: # Cap it
                            break
                            
            if not reviews:
                 return {
                    "product_name": product_title,
                    "reviews": [],
                    "status": "error",
                    "message": "Could not find any reviews on this page. Amazon might be hiding them. Try manually pasting them."
                }
                    
            return {
                "product_name": product_title,
                "reviews": reviews,
                "status": "success"
            }
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code in [403, 429, 503]:
                return {
                    "product_name": "Blocked by Amazon",
                    "reviews": [],
                    "status": "error",
                    "message": "Amazon blocked the automated request. Please copy and paste the reviews into the manual text box instead."
                }
            return {
                "product_name": "Unknown",
                "reviews": [],
                "status": "error",
                "message": str(e)
            }
        except Exception as e:
            return {
                "product_name": "Unknown",
                "reviews": [],
                "status": "error",
                "message": str(e)
            }

    def scrape_flipkart(self, url: str) -> Dict:
        """Basic scraper for Flipkart product reviews."""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            # Extract product title
            title_element = soup.find('span', {'class': 'B_NuCI'}) or soup.find('span', {'class': 'VU-Tz5'})
            if not title_element:
                title_element = soup.find('h1')
            product_title = title_element.get_text(strip=True) if title_element else "Unknown Flipkart Product"
            
            # Extract reviews
            reviews = []
            
            # Flipkart review containers
            review_elements = soup.find_all('div', {'class': 'col _2wzgFH'})
            if not review_elements:
                 review_elements = soup.find_all('div', {'class': 'EKr-tv'})
            if not review_elements:
                 review_elements = soup.find_all('div', {'class': 'RcXBOT'}) # another common one

            for element in review_elements:
                text_el = element.find('div', {'class': 't-ZTKy'}) or element.find('div', {'class': 'Zmyqqu'})
                rating_el = element.find('div', {'class': '_3LWZlK'}) or element.find('div', {'class': 'XQDdHH'})
                
                if text_el:
                    review_text = text_el.get_text(strip=True)
                    if review_text.endswith("READ MORE"):
                        review_text = review_text[:-9].strip()
                        
                    rating = 0
                    if rating_el:
                        rating_match = re.search(r'(\d+\.?\d*)', rating_el.get_text())
                        if rating_match:
                            rating = float(rating_match.group(1))
                    
                    reviews.append({
                        "text": review_text,
                        "rating": rating
                    })
                    
            # Check for bot block
            if "Login to Flipkart" in response.text or "prove you are human" in response.text.lower():
                return {
                    "product_name": "Blocked by Flipkart",
                    "reviews": [],
                    "status": "error",
                    "message": "Flipkart blocked the automated request. Please copy and paste the reviews into the manual text box instead."
                }
                    
            # Fallback if standard classes not found
            if not reviews:
                paragraphs = soup.find_all('p')
                for p in paragraphs:
                    text = p.get_text(strip=True)
                    if len(text) > 40:
                        reviews.append({"text": text, "rating": 0})
                        if len(reviews) >= 15:
                            break

            if not reviews:
                 return {
                    "product_name": product_title,
                    "reviews": [],
                    "status": "error",
                    "message": "Could not find any reviews on this page. Flipkart might be hiding them. Try manually pasting them."
                }
                    
            return {
                "product_name": product_title,
                "reviews": reviews,
                "status": "success"
            }
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code in [403, 429, 503]:
                return {
                    "product_name": "Blocked by Flipkart",
                    "reviews": [],
                    "status": "error",
                    "message": "Flipkart blocked the automated request. Please copy and paste the reviews into the manual text box instead."
                }
            return {
                "product_name": "Unknown",
                "reviews": [],
                "status": "error",
                "message": str(e)
            }
        except Exception as e:
            return {
                "product_name": "Unknown",
                "reviews": [],
                "status": "error",
                "message": str(e)
            }

    def process_manual_input(self, text: str) -> Dict:
        """Process manually pasted reviews when scraping is blocked."""
        # Simple heuristic to split text blocks into simulated individual reviews
        # In a real app, users might paste a large block of text.
        paragraphs = [p.strip() for p in text.split('\n') if len(p.strip()) > 10]
        
        reviews = []
        for p in paragraphs:
            reviews.append({
                "text": p,
                "rating": 0 # Unknown for manual input unless formatted specifically
            })
            
        return {
            "product_name": "Manually Input Product",
            "reviews": reviews,
            "status": "success"
        }

scraper = ReviewScraper()