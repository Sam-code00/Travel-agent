import requests
import json
from config import Config

def get_travel_recommendations(user_history):
    """
    Generates travel recommendations using local Ollama instance.
    user_history: List of dicts [{'city': 'Paris', 'status': 'visited'}, ...]
    """
    
    prompt = f"""
    You are an expert travel advisor. 
    based on this travel history: {json.dumps(user_history)}, suggest 3 new cities to visit.
    
    Return ONLY a JSON object with this structure:
    {{
        "recommendations": [
            {{
                "city": "City Name",
                "country": "Country",
                "reason": "Why they should visit (1 sentence)"
            }}
        ]
    }}
    Do not add any text outside the JSON.
    """
    
    try:
        response = requests.post(
            f"{Config.OLLAMA_BASE_URL}/api/generate",
            json={
                "model": "llama3",  # Configurable model
                "prompt": prompt,
                "stream": False,
                "format": "json"
            },
            timeout=30 
        )
        
        if response.status_code == 200:
            result = response.json()
            return json.loads(result['response'])
        else:
            print(f"Ollama Error: {response.text}")
            return None
            
    except Exception as e:
        print(f"AI Service Error: {e}")
        return None
