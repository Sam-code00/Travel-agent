import requests
from config import Config
import time

class AmadeusClient:
    def __init__(self):
        self.base_url = "https://test.api.amadeus.com/v2"
        self.token = None
        self.token_expiry = 0

    def get_token(self):
        if self.token and time.time() < self.token_expiry:
            return self.token

        if not Config.AMADEUS_CLIENT_ID or not Config.AMADEUS_CLIENT_SECRET:
            print("Amadeus credentials missing")
            return None

        url = "https://test.api.amadeus.com/v1/security/oauth2/token"
        headers = {'Content-Type': 'application/x-www-form-urlencoded'}
        data = {
            'grant_type': 'client_credentials',
            'client_id': Config.AMADEUS_CLIENT_ID,
            'client_secret': Config.AMADEUS_CLIENT_SECRET
        }

        try:
            response = requests.post(url, headers=headers, data=data)
            if response.status_code == 200:
                result = response.json()
                self.token = result['access_token']
                self.token_expiry = time.time() + result['expires_in'] - 60 # Buffer
                return self.token
            else:
                print(f"Token Error: {response.text}")
                return None
        except Exception as e:
            print(f"Connection Error: {e}")
            return None

    def search_flights(self, origin, destination, date, max_price=None):
        token = self.get_token()
        if not token:
            # Return Mock Data if API fails/missing
            return self.get_mock_flights(origin, destination)

        url = f"{self.base_url}/shopping/flight-offers"
        headers = {'Authorization': f'Bearer {token}'}
        params = {
            'originLocationCode': origin,
            'destinationLocationCode': destination,
            'departureDate': date,
            'adults': 1,
            'max': 10
        }
        if max_price:
            params['maxPrice'] = int(max_price)

        try:
            response = requests.get(url, headers=headers, params=params)
            if response.status_code == 200:
                return self.parse_results(response.json())
            else:
                print(f"Search Error: {response.text}")
                return self.get_mock_flights(origin, destination)
        except Exception as e:
            print(f"Search Exception: {e}")
            return self.get_mock_flights(origin, destination)

    def parse_results(self, data):
        flights = []
        for offer in data.get('data', []):
            itinerary = offer['itineraries'][0]
            segment = itinerary['segments'][0]
            price = offer['price']['total']
            formatted_price = f"{offer['price']['currency']} {price}"
            
            flight = {
                'airline': segment['carrierCode'], # In real app, map code to name
                'flight_number': f"{segment['carrierCode']} {segment['number']}",
                'departure': segment['departure']['at'].replace('T', ' '),
                'arrival': segment['arrival']['at'].replace('T', ' '),
                'duration': itinerary['duration'][2:], # Strip PT
                'price': formatted_price,
                'stops': len(itinerary['segments']) - 1
            }
            flights.append(flight)
        return flights

    def get_mock_flights(self, origin, destination):
        # Fallback data
        return [
            {
                'airline': 'MockAir',
                'flight_number': 'MA101',
                'departure': '2025-05-15 10:00',
                'arrival': '2025-05-15 14:00',
                'duration': '4H',
                'price': 'USD 450.00',
                'stops': 0
            },
            {
                'airline': 'TestWings',
                'flight_number': 'TW99',
                'departure': '2025-05-15 18:30',
                'arrival': '2025-05-16 06:30',
                'duration': '8H',
                'price': 'USD 320.50',
                'stops': 1
            }
        ]

flight_service = AmadeusClient()
