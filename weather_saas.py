from flask import Flask, request, jsonify
import requests
from datetime import datetime, timezone

app = Flask(__name__)

API_TOKEN = "" 
WEATHER_API_KEY = ""

@app.route('/weather', methods=['POST'])
def get_weather():
    data = request.get_json()

    if not data or not all(k in data for k in ("token", "requester_name", "location", "date")):
        return jsonify({"error": "Missing required fields"}), 400

    if API_TOKEN and data["token"] != API_TOKEN:
        return jsonify({"error": "Invalid token"}), 403

    location = data["location"]
    date = data["date"]

    # Запит до Visual Crossing API
    url = f"https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{location}/{date}?unitGroup=metric&key={WEATHER_API_KEY}&contentType=json"
    
    try:
        response = requests.get(url)
        if response.status_code != 200:
            return jsonify({"error": "Failed to fetch weather"}), 500
        
        weather_data = response.json()
        day_data = weather_data['days']

        result = {
            "requester_name": data["requester_name"],
            "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "location": location,
            "date": date,
            "weather": {
                "temp_c": day_data.get("temp"),
                "wind_kph": day_data.get("windspeed"),
                "pressure_mb": day_data.get("pressure"),
                "humidity": day_data.get("humidity")
            }
        }
        return jsonify(result), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)