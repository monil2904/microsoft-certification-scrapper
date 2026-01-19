import requests
import json
import time
import os

class MSLearnScraper:
    BASE_URL = "https://learn.microsoft.com/api/contentbrowser/search/credentials"
    BASE_WEB_URL = "https://learn.microsoft.com"
    
    def __init__(self):
        self.credentials = []
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        })

    def fetch_all(self):
        print("Starting extraction from Microsoft Learn API...")
        skip = 0
        top = 30 # Page size
        total_fetched = 0
        
        while True:
            params = {
                "locale": "en-us",
                "$top": top,
                "$skip": skip,
                "facet": ["roles", "products", "levels", "credential_types"],
                "$orderBy": "title"
            }
            
            try:
                print(f"Fetching records (skip={skip})...")
                response = self.session.get(self.BASE_URL, params=params, timeout=15)
                response.raise_for_status()
                data = response.json()
                
                results = data.get('results', [])
                if not results:
                    print("No more results found.")
                    break
                    
                self.credentials.extend(results)
                count = len(results)
                total_fetched += count
                print(f"Fetched {count} items. Total: {total_fetched}")
                
                if count < top:
                    # End of list if we got fewer than requested
                    print("Reached end of data.")
                    break
                    
                skip += top
                time.sleep(1) # Polite delay
                
            except Exception as e:
                print(f"Error fetching data: {e}")
                break
        
        return self.credentials

    def process_and_save(self):
        # Skip saving raw files to disk as per user request
        print("\n" + "="*30)
        print("Auto-starting Normalization (Direct Memory Pass)...")
        try:
            from normalizer import Normalizer
            norm = Normalizer()
            return norm.process_data(self.credentials)
        except Exception as e:
            print(f"Error during auto-normalization: {e}")
            return None

if __name__ == "__main__":
    scraper = MSLearnScraper()
    scraper.fetch_all()
    scraper.process_and_save()

