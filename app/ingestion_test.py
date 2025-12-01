import requests

url = "http://localhost:8001/api/ingest/rules"

file_path = "../rules/rules_chess.txt"

with open(file_path, "rb") as f:
    files = {
        "file": (file_path, f, "text/plain")
    }
    data = {
        "game_name": "chess"
    }

    response = requests.post(url, data=data, files=files)

print("Status:", response.status_code)
print("Response:", response.text)
