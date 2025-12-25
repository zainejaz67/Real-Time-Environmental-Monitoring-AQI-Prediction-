from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
from typing import List
from prometheus_fastapi_instrumentator import Instrumentator
from prometheus_client import Counter, Histogram

# Load the trained ARIMA model
model_path = "best_arima_model.pkl"
try:
    model = joblib.load(model_path)
except FileNotFoundError:
    raise RuntimeError("The ARIMA model file is not found. Train the model and save it as 'best_arima_model.pkl'.")

# Initialize FastAPI app
app = FastAPI(
    title="ARIMA Model Deployment",
    description="An API to forecast Air Quality Index (AQI) using a trained ARIMA model.",
    version="1.0"
)

# Initialize Prometheus metrics
instrumentator = Instrumentator()

# Define the input schema
class PredictionRequest(BaseModel):
    timestamps: int  # Number of future timestamps to predict

# Define the response schema
class PredictionResponse(BaseModel):
    forecast: List[float]  # Predicted AQI values
    timestamps: List[int]  # Timestamp indices for the predictions

# API Root endpoint
@app.get("/")
def root():
    return {"message": "Welcome to the ARIMA Model API. Use the /predict endpoint for AQI forecasts."}

# Prediction endpoint
@app.post("/predict", response_model=PredictionResponse)
def predict_aqi(request: PredictionRequest):
    try:
        # Use the ARIMA model to make predictions
        forecast = model.forecast(steps=request.timestamps)
        forecast_list = forecast.tolist()
        
        # Prepare timestamps for the response (as indices)
        timestamps = list(range(len(forecast_list)))

        return PredictionResponse(forecast=forecast_list, timestamps=timestamps)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {e}")

# Apply Prometheus instrumentation
instrumentator.instrument(app)

# Expose Prometheus metrics at /metrics endpoint
@app.get("/metrics")
def metrics():
    return Instrumentator().expose(app)
