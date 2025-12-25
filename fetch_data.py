import requests
import json
import os
from datetime import datetime
import subprocess

# OpenWeatherMap API details
API_KEY = "3ef778efe49448aa860f59d029013fa5"
WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
AIR_QUALITY_URL = "https://api.openweathermap.org/data/2.5/air_pollution"

# Define location (latitude and longitude for Islamabad)
LATITUDE = 33.6844  # Latitude for Islamabad
LONGITUDE = 73.0479  # Longitude for Islamabad

# Function to fetch weather data
def fetch_weather_data(lat, lon):
    params = {
        "lat": lat,
        "lon": lon,
        "appid": API_KEY,
        "units": "metric"  # Get temperature in Celsius
    }
    response = requests.get(WEATHER_URL, params=params)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Failed to fetch weather data: {response.status_code}")
        return None

# Function to fetch air quality data
def fetch_air_quality_data(lat, lon):
    params = {
        "lat": lat,
        "lon": lon,
        "appid": API_KEY
    }
    response = requests.get(AIR_QUALITY_URL, params=params)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Failed to fetch air quality data: {response.status_code}")
        return None

# Function to save data to JSON files
def save_data(data, data_type):
    filename = f"data/{data_type}.json"  # Use a single file for each data type
    os.makedirs("data", exist_ok=True)  # Create the data directory if it doesn't exist

    # Load existing data if the file exists
    if os.path.exists(filename):
        with open(filename, "r") as file:
            try:
                existing_data = json.load(file)
            except json.JSONDecodeError:
                existing_data = []  # Initialize as empty if the file is corrupted or empty
    else:
        existing_data = []

    # Append the new data with a timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    existing_data.append({"timestamp": timestamp, "data": data})

    # Save the updated data back to the file
    with open(filename, "w") as file:
        json.dump(existing_data, file, indent=4)

    print(f"{data_type.capitalize()} data appended to {filename}")

    # Add the file to DVC for versioning (commented out)
    # add_to_dvc(filename)

# Function to add the file to DVC
def add_to_dvc(filename):
    try:
        # DVC add command to track the file (commented out)
        # subprocess.run(["dvc", "add", filename], check=True)
        # print(f"Added {filename} to DVC")
        pass
    except subprocess.CalledProcessError as e:
        print(f"Failed to add {filename} to DVC: {e}")

# Function to commit changes to Git and DVC
def commit_changes():
    try:
        # Push changes to DVC remote storage (commented out)
        # subprocess.run(["dvc", "push"], check=True)
        # print("Data pushed to DVC remote storage.")
        pass
    except subprocess.CalledProcessError as e:
        print(f"Failed to push changes to DVC: {e}")
    
    try:
        # Git commit changes for both data and .dvc files (commented out)
        # subprocess.run(["git", "add", "."], check=True)  # Add all changes to git
        # subprocess.run(["git", "commit", "-m", "Added weather and air quality data"], check=True)
        # print("Git commit successful.")
        
        # Push changes to Git remote storage (commented out)
        # subprocess.run(["git", "push"], check=True)
        # print("Git data pushed successfully.")
        pass
    except subprocess.CalledProcessError as e:
        print(f"Failed to commit or push changes to Git: {e}")

# Main function to fetch and save data
def main():
    print("Fetching data...")

    # Fetch weather data
    weather_data = fetch_weather_data(LATITUDE, LONGITUDE)
    if weather_data:
        save_data(weather_data, "weather")

    # Fetch air quality data
    air_quality_data = fetch_air_quality_data(LATITUDE, LONGITUDE)
    if air_quality_data:
        save_data(air_quality_data, "air_quality")

    # Commit all changes after DVC is done (commented out)
    # commit_changes()

# Run the main function
if __name__ == "__main__":
    main()
