from flask import Flask, jsonify
import urllib.request
import json

app = Flask(__name__)

BOSTON_LAT = 42.3601
BOSTON_LON = -71.0589

def get_weather():
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={BOSTON_LAT}&longitude={BOSTON_LON}"
        f"&daily=temperature_2m_max,temperature_2m_min,weathercode,precipitation_sum"
        f"&timezone=America%2FNew_York"
        f"&temperature_unit=celsius"
        f"&forecast_days=5"
    )
    with urllib.request.urlopen(url) as response:
        return json.loads(response.read())

WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Foggy", 48: "Icy fog", 51: "Light drizzle", 53: "Drizzle",
    55: "Heavy drizzle", 61: "Light rain", 63: "Rain", 65: "Heavy rain",
    71: "Light snow", 73: "Snow", 75: "Heavy snow", 80: "Rain showers",
    81: "Heavy showers", 82: "Violent showers", 95: "Thunderstorm",
    96: "Thunderstorm with hail", 99: "Heavy thunderstorm with hail"
}

@app.route("/", methods=["GET"])
def home():
    return """
    <html>
    <head>
        <title>Boston Weather</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 700px; margin: 60px auto; background: #f0f4f8; color: #333; }
            h1 { color: #1a3a5c; }
            .card { background: white; border-radius: 12px; padding: 20px 28px; margin: 16px 0; box-shadow: 0 2px 8px rgba(0,0,0,0.08); display: flex; justify-content: space-between; align-items: center; }
            .date { font-weight: bold; font-size: 1.1em; }
            .condition { color: #555; font-size: 0.95em; }
            .temps { text-align: right; }
            .max { font-size: 1.4em; font-weight: bold; color: #e06c00; }
            .min { color: #0077b6; font-size: 0.95em; }
            .rain { font-size: 0.85em; color: #666; margin-top: 4px; }
            .subtitle { color: #666; margin-top: -10px; margin-bottom: 24px; }
        </style>
    </head>
    <body>
        <h1>🌤 Boston Weather Forecast</h1>
        <p class="subtitle">5-day forecast in °C — powered by Open-Meteo</p>
        <script>
            fetch('/api/weather')
                .then(r => r.json())
                .then(data => {
                    if (data.error) { document.body.innerHTML += '<p style="color:red;">Error: ' + data.error + '</p>'; return; }
                    data.forecast.forEach(day => {
                        document.body.innerHTML += `
                        <div class="card">
                            <div>
                                <div class="date">${day.date}</div>
                                <div class="condition">${day.condition}</div>
                                <div class="rain">🌧 ${day.precipitation_mm} mm precipitation</div>
                            </div>
                            <div class="temps">
                                <div class="max">${day.max_temp_c}°C</div>
                                <div class="min">↓ ${day.min_temp_c}°C</div>
                            </div>
                        </div>`;
                    });
                });
        </script>
    </body>
    </html>
    """

@app.route("/api/weather", methods=["GET"])
def weather():
    try:
        data = get_weather()
        daily = data["daily"]
        forecast = []
        for i in range(len(daily["time"])):
            code = daily["weathercode"][i]
            forecast.append({
                "date": daily["time"][i],
                "max_temp_c": daily["temperature_2m_max"][i],
                "min_temp_c": daily["temperature_2m_min"][i],
                "condition": WEATHER_CODES.get(code, f"Code {code}"),
                "precipitation_mm": daily["precipitation_sum"][i]
            })
        return jsonify({"city": "Boston, MA", "forecast": forecast})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)
