import requests

url = "http://localhost:8001/api/chat"
data = {"question": "how exactly do you win in tictactoe?"}

response = requests.post(url, json=data)
print(response.status_code)
print(response.text)
print(response.json()["answer"] or response.json()["error"])