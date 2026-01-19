import requests
import json
import os

def discover():
    print("Checking Microsoft Learn data source...")
    
    # Endpoint identified by browser analysis
    url = "https://learn.microsoft.com/api/contentbrowser/search/credentials"
    params = {
        "locale": "en-us",
        "$top": 1,
        "facet": ["roles", "products", "levels", "credential_types"],
        "$orderBy": "title"
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        print(f"✅ Confirmed API Endpoint: {url}")
        print(f"✅ Response Status: {response.status_code}")
        
        if 'results' in data and len(data['results']) > 0:
            print("✅ Data Structure Verified: 'results' key found.")
            sample = data['results'][0]
            print("\nSample Credential Found:")
            print(json.dumps(sample, indent=2))
            
            # Save sample for validaton
            os.makedirs("output", exist_ok=True)
            with open("output/api_sample.json", "w", encoding='utf-8') as f:
                json.dump(sample, f, indent=2)
            print("\nSaved sample to output/api_sample.json")
            return True
        else:
            print("❌ Unexpected JSON structure (no 'results').")
            return False
            
    except Exception as e:
        print(f"❌ Connection failed: {str(e)}")
        return False

if __name__ == "__main__":
    discover()
