import requests

response = requests.get("https://api.roic.ai/v2/stock-prices/latest/AAPL?apikey=YOUR_API_KEY")
data = response.json()
print(data)