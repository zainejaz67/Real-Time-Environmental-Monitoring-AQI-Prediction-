import pandas as pd
import numpy as np
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller
from sklearn.metrics import mean_squared_error, mean_absolute_error
import mlflow
import joblib
import matplotlib.pyplot as plt
from itertools import product  # for generating grid of parameters

# Load the data
df = pd.read_csv("air_quality_data.csv")
df['timestamp'] = pd.to_datetime(df['timestamp'])
df.set_index('timestamp', inplace=True)

# Select AQI for forecasting
aqi = df['aqi']

# Check stationarity using the Augmented Dickey-Fuller test
adf_result = adfuller(aqi)
print(f"ADF Statistic: {adf_result[0]}")
print(f"p-value: {adf_result[1]}")
if adf_result[1] > 0.05:
    print("Data is non-stationary. Differencing is required.")
else:
    print("Data is stationary. Differencing is not required.")

# Start a new MLflow experiment
mlflow.set_experiment("ARIMA_AQI_Forecasting")

# Hyperparameter Grid for ARIMA
p_values = [0, 1, 2, 3]
d_values = [0, 1]
q_values = [0, 1, 2]
param_grid = list(product(p_values, d_values, q_values))  # Create combinations of parameters

# Log experiment
with mlflow.start_run():
    best_rmse = float('inf')  # To track the best RMSE
    best_mae = float('inf')   # To track the best MAE
    best_model = None
    best_params = None

    # Iterate over the grid of parameters
    for p, d, q in param_grid:
        print(f"Evaluating ARIMA({p},{d},{q})...")
        
        # Start a nested MLflow run for each set of parameters
        with mlflow.start_run(nested=True):
            # Log ARIMA parameters
            mlflow.log_param("p", p)
            mlflow.log_param("d", d)
            mlflow.log_param("q", q)

            try:
                # Fit ARIMA model with current parameters
                model = ARIMA(aqi, order=(p, d, q))
                model_fit = model.fit()

                # Forecast the AQI for the entire time period
                forecast = model_fit.predict(start=0, end=len(aqi) - 1)

                # Evaluate the model using RMSE and MAE
                rmse = np.sqrt(mean_squared_error(aqi, forecast))
                mae = mean_absolute_error(aqi, forecast)

                # Log metrics with MLflow
                mlflow.log_metric("RMSE", rmse)
                mlflow.log_metric("MAE", mae)

                # Track the best model based on RMSE and MAE
                if rmse < best_rmse and mae < best_mae:
                    best_rmse = rmse
                    best_mae = mae
                    best_model = model_fit
                    best_params = (p, d, q)

            except Exception as e:
                print(f"Failed to fit ARIMA({p},{d},{q}): {e}")
                continue

    # Log the best model parameters
    if best_params:
        p, d, q = best_params
        print(f"Best ARIMA Model: ARIMA({p},{d},{q}) with RMSE: {best_rmse} and MAE: {best_mae}")
        mlflow.log_param("best_p", p)
        mlflow.log_param("best_d", d)
        mlflow.log_param("best_q", q)
        mlflow.log_metric("best_RMSE", best_rmse)
        mlflow.log_metric("best_MAE", best_mae)

        # Save and log the best model
        joblib.dump(best_model, 'best_arima_model.pkl')
        mlflow.log_artifact('best_arima_model.pkl')

        # Log the dataset as an artifact
        mlflow.log_artifact('air_quality_data.csv')

        # Plot the results for the best model
        forecast = best_model.predict(start=0, end=len(aqi) - 1)
        plt.figure(figsize=(12, 6))
        plt.plot(aqi.index, aqi.values, label='True Values', color='blue')
        plt.plot(aqi.index, forecast, label='Predicted Values', color='red', linestyle='--')
        plt.title(f'ARIMA({p},{d},{q}) Model: AQI Prediction')
        plt.xlabel('Timestamp')
        plt.ylabel('Air Quality Index (AQI)')
        plt.legend()
        plt.grid()

        # Save the plot
        plt.savefig('best_arima_aqi_plot.png')

        # Log the plot as an artifact
        mlflow.log_artifact('best_arima_aqi_plot.png')

        # Show the plot
        plt.show()

        # Log accuracy
        accuracy = 100 - (best_rmse / np.mean(aqi) * 100)
        mlflow.log_metric("Accuracy", accuracy)

        print(f"Best ARIMA Model RMSE: {best_rmse}")
        print(f"Best ARIMA Model MAE: {best_mae}")
        print(f"Best ARIMA Model Accuracy: {accuracy}%")
