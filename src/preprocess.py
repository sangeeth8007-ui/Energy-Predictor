import pandas as pd

# Load dataset
df = pd.read_csv("../data/energydata_complete.csv")

print("Dataset loaded")

# Convert date column to datetime
df["date"] = pd.to_datetime(df["date"])

# Extract time features
df["hour"] = df["date"].dt.hour
df["day"] = df["date"].dt.day
df["month"] = df["date"].dt.month

# Drop useless columns
df = df.drop(columns=["rv1", "rv2"])

print("Columns after preprocessing:")
print(df.columns)

print(df.head())
import numpy as np

# Simulate building size (square feet)
df["building_size"] = np.random.randint(500, 5000, size=len(df))

# Scale energy consumption based on building size
df["scaled_energy"] = df["Appliances"] * (df["building_size"] / 1000)

print("New Features Added")

print(df[["Appliances", "building_size", "scaled_energy"]].head())
df.to_csv("data/processed_energy_data.csv", index=False)

print("Processed dataset saved")