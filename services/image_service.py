import requests
from config import Config
import random

def get_destination_image(query):
    """
    Fetches a high-quality image URL for a destination from Unsplash.
    """
    if not Config.UNSPLASH_ACCESS_KEY:
        return f"https://source.unsplash.com/random/?{query},landmark"

    try:
        url = f"https://api.unsplash.com/search/photos"
        params = {
            "query": f"{query} landmark travel",
            "orientation": "landscape",
            "per_page": 1,
            "client_id": Config.UNSPLASH_ACCESS_KEY
        }
        
        response = requests.get(url, params=params, timeout=5)
        data = response.json()
        
        if data['results']:
            return data['results'][0]['urls']['regular']
        
    except Exception as e:
        print(f"Unsplash Error: {e}")
        
    # Fallback if API fails or no key
    return f"https://source.unsplash.com/random/?{query},travel"
