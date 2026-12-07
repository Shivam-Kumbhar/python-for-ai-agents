import matplotlib.pyplot as plt
import requests
from datetime import datetime, timedelta
import pandas as pd

# Calculate dates
today = datetime.now()  # noqa: DTZ005
week_ago = today - timedelta(days=7)
longi = 74.00
lati = 17.69

# Format dates for API (YYYY-MM-DD)
start_date = week_ago.strftime("%Y-%m-%d")
end_date = today.strftime("%Y-%m-%d")
# hey
# Get Paris weather for past week
url = f"https://api.open-meteo.com/v1/forecast?latitude={lati}&longitude={longi}&start_date={start_date}&end_date={end_date}&daily=temperature_2m_max,temperature_2m_min"

response = requests.get(url)
data = response.json()
# print(data)
# info_needed= data["daily"]
# print(info_needed)
# hi brother
# Extract the daily data
daily_data = data["daily"]

# Create a DataFrame
df = pd.DataFrame(
    {
        "date": daily_data["time"],
        "max_temp": daily_data["temperature_2m_max"],
        "min_temp": daily_data["temperature_2m_min"],
    }
)

# Convert date strings to datetime
df["date"] = pd.to_datetime(df["date"])

# print(df)

# Create the plot
plt.figure(figsize=(10, 6))
plt.plot(df["date"], df["max_temp"], marker="o", label="max temp")
plt.plot(df["date"], df["min_temp"], marker="o", label="Min Temp")

# Add labels and title
plt.xlabel("Date")
plt.ylabel("Temperature (°C)")
plt.title("satara Weather - Past 7 Days")
plt.legend()

# Rotate x-axis labels for readability
plt.xticks(rotation=45)
plt.tight_layout()

# Save the plot
plt.savefig("weather_chart.png")
plt.show()
