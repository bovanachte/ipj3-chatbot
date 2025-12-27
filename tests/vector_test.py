# import requests
#
# url = "http://localhost:8001/api/chat"
# data = {"question": "Welke spellen kan je me nog aanraden?", "player_id": "player_c0fb0f"}
#
# response = requests.post(url, json=data)
# print(response.status_code)
# print(response.text)
# print(response.json()["answer"] or response.json()["error"])