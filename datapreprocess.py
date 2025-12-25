import pandas as pd
import json

# Convert JSON data to CSV
def json_to_csv(input_file, output_file):
    # Read the input JSON file
    with open(input_file, "r") as file:
        data = json.load(file)
    
    # Check if data is loaded correctly
    if not data:
        print("No data found in the JSON file.")
        return
    
    print(f"Data loaded: {data[:2]}...")  # Print first two records for inspection
    
    # Prepare data for CSV conversion
    records = []
    for entry in data:
        # Check if the structure is correct for each entry
        try:
            timestamp = entry["timestamp"]
            coord = entry["data"]["coord"]
            aqi = entry["data"]["list"][0]["main"]["aqi"]
            components = entry["data"]["list"][0]["components"]
            
            # Flatten the nested data structure
            record = {
                "timestamp": timestamp,  # Add timestamp for the row
                "lon": coord["lon"],
                "lat": coord["lat"],
                "aqi": aqi,
                "co": components["co"],
                "no": components["no"],
                "no2": components["no2"],
                "o3": components["o3"],
                "so2": components["so2"],
                "pm2_5": components["pm2_5"],
                "pm10": components["pm10"],
                "nh3": components["nh3"]
            }
            records.append(record)
        except KeyError as e:
            print(f"Missing key: {e} in entry {entry}")
    
    # Check if records were populated
    if not records:
        print("No records to write to CSV.")
        return
    
    # Convert records to DataFrame
    df = pd.DataFrame(records)
    
    # Save the DataFrame to CSV
    df.to_csv(output_file, index=False)
    print(f"Data successfully written to {output_file}")

# Example usage:
input_file = "C:/Users/92335/course-project-zainejaz67/data/air_quality.json"
output_file = "air_quality_data.csv"  # Your desired output CSV file path

json_to_csv(input_file, output_file)




