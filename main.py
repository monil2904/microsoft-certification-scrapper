from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
import os
import json
from scraper import MSLearnScraper

app = FastAPI(title="MS Certification Scraper API")

# Ensure output directory exists
OUTPUT_DIR = "output"
JSON_PATH = os.path.join(OUTPUT_DIR, "credentials.json")

@app.get("/")
def read_root():
    return {
        "message": "Microsoft Certification Scraper API is running",
        "endpoints": {
            "/scrape": "Trigger a fresh scan of Microsoft Learn",
            "/certificates": "Get the latest cached JSON results",
            "/data": "Run scan and get data immediately (may take time)"
        }
    }

@app.get("/scrape")
def trigger_scrape():
    try:
        scraper = MSLearnScraper()
        scraper.fetch_all()
        scraper.process_and_save()
        return {"status": "success", "message": "Scrape completed and data saved to output/credentials.json"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/certificates")
def get_certificates():
    if not os.path.exists(JSON_PATH):
        raise HTTPException(status_code=404, detail="JSON file not found. Please run /scrape first.")
    
    with open(JSON_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data

@app.get("/data")
def run_and_get_data():
    try:
        scraper = MSLearnScraper()
        scraper.fetch_all()
        data = scraper.process_and_save()
        
        if data:
            return data
        else:
            raise HTTPException(status_code=500, detail="Scrape failed to return data")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
