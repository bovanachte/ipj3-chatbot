import requests

url = "http://localhost:8001/api/chat"
data = {"question": "In advanced_chess what is the main goal of the middlegame?"}

response = requests.post(url, json=data)
print(response.status_code)
print(response.text)
print(response.json()["answer"] or response.json()["error"])