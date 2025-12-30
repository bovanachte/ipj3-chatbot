# import requests
#
# url = "http://localhost:8001/api/chat"
# data = {"question": "Welke spellen kan je me nog aanraden?", "player_id": "player_c0fb0f", "team_id": 18}
# # data = {"question": "Wat zijn de regels van Blokus?", "team_id": 18}
#
# response = requests.post(url, json=data)
# print(response.status_code)
# print(response.text)
# print(response.json()["answer"] or response.json()["error"])