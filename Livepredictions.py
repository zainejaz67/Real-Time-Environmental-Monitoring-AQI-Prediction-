import time
import requests
from datetime import datetime

API_KEY = "3ef778efe49448aa860f59d029013fa5"
AIR_QUALITY_URL = "https://api.openweathermap.org/data/2.5/air_pollution"
FASTAPI_URL = "http://localhost:8000/predict"

# Fetch air quality data from OpenWeather API
def fetch_openweather_data():
    print("Fetching air quality data from OpenWeather...")
    params = {"lat": 33.6844, "lon": 73.0479, "appid": API_KEY}  # Example coordinates (Islamabad)
    try:
        response = requests.get(AIR_QUALITY_URL, params=params)
        data = response.json()
        if response.status_code == 200:
            aqi = data["list"][0]["main"]["aqi"]
            components = data["list"][0]["components"]
            timestamp = data["list"][0]["dt"]
            print(f"Data fetched: {data}")
            return aqi, components, timestamp
        else:
            print(f"Failed to fetch data. Status code: {response.status_code}")
            return None, None, None
    except Exception as e:
        print(f"Error fetching data: {e}")
        return None, None, None

# Send the data to FastAPI for AQI prediction
def send_to_fastapi(timestamps):
    payload = {"timestamps": timestamps}  # Request for 1 timestamp prediction
    try:
        response = requests.post(FASTAPI_URL, json=payload)
        if response.status_code == 200:
            result = response.json()
            forecast = result["forecast"]
            forecast_timestamps = result["timestamps"]
            print(f"Prediction from FastAPI: {forecast}")
            return forecast, forecast_timestamps
        else:
            print(f"Error from FastAPI: {response.status_code}")
            return None, None
    except Exception as e:
        print(f"Error sending data to FastAPI: {e}")
        return None, None

# Compare OpenWeather and FastAPI results for accuracy (percentage-based)
def compare_results(openweather_aqi, fastapi_forecast):
    print(f"Comparing OpenWeather AQI: {openweather_aqi} with FastAPI forecast: {fastapi_forecast}")
    if openweather_aqi is not None and fastapi_forecast is not None:
        # Calculate accuracy percentage
        predicted_aqi = fastapi_forecast[0]
        accuracy_percentage = (1 - abs(predicted_aqi - openweather_aqi) / openweather_aqi) * 100
        
        print(f"Prediction Accuracy: {accuracy_percentage:.2f}%")
    else:
        print("Could not compare due to missing data.")

# Manually run the job for testing
def job():
    print(f"Running job at {datetime.now()}")
    openweather_aqi, components, timestamp = fetch_openweather_data()
    
    if openweather_aqi is None:
        print("Failed to fetch OpenWeather data. Exiting job.")
        return

    print(f"OpenWeather AQI: {openweather_aqi}")
    
    # Request a single prediction from FastAPI
    num_predictions = 1  # Set for a single prediction (timestamp 1)
    
    # Send data to FastAPI and get predictions
    fastapi_forecast, fastapi_timestamps = send_to_fastapi(num_predictions)
    
    if fastapi_forecast is None:
        print("Failed to get predictions from FastAPI. Exiting job.")
        return
    
    print(f"FastAPI Forecast: {fastapi_forecast}")
    print(f"FastAPI Timestamps: {fastapi_timestamps}")

    # Compare results
    compare_results(openweather_aqi, fastapi_forecast)

# Temporarily comment out the scheduler for manual testing
# schedule.every(1).hour.do(job)

# Run the job manually for testing
job()

# Uncomment below if you want to run the schedule later
# while True:
#     schedule.run_pending()
#     time.sleep(60)  # Wait for a minute before checking again
