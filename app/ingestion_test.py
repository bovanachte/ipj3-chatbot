import requests

url = "http://localhost:8001/bot/ingest/tictactoe"
data = {"question": "What are the rules of Connect 4?"}

response = requests.post(url)

print("Status:", response.status_code)
print("Response:", response.json())