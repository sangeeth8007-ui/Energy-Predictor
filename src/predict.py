import pandas as pd
import pickle

# Load trained model
with open("../models/energy_model.pkl", "rb") as f:
    model = pickle.load(f)

# Load processed dataset
df = pd.read_csv("../data/processed_energy_data.csv")

# Use the latest row as input
latest_data = df.drop(columns=["Appliances", "date"]).iloc[-1:]

# Predict energy consumption
prediction = model.predict(latest_data)

print("Predicted Energy Consumption:", prediction[0])