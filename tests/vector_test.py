# import requests
#
# url = "http://localhost:8001/api/chat"
# # data = {"question": "Welke spellen kan je me nog aanraden?", "player_id": "player_c0fb0f", "team_id": 18}
#
# data = {
#     "question": "En hoe win je?",
#     "context": {
#         "team_id": "18",
#         "game_name": "Blokus",
#         "page_url": "/games/blokus"
#     },
#     "history": [
#         {"role": "user", "content": "Wat zijn de regels van Blokus?"},
#         {"role": "assistent", "content": "Hier zijn de regels van Blokus: 1.  Elke speler heeft 21 unieke stukken (polyomino’s). 2.  Startpositie wordt random toegewezen aan speler. 3.  Elk geplaatst stuk levert punten op, afhankelijk van de grootte van het stuk. 4.  Een stuk van 5 blokjes is 5 punten waard. 5.  Een stuk van 4 blokjes is 4 punten waard. 6.  Stukken van dezelfde kleur mogen elkaar nooit raken via een zijde. 7.  Een stuk mag wel de zijden van stukken van een andere speler raken. 8.  Een stuk moet volledig binnen het bord passen. 9.  Het spel eindigt wanneer alle spelers niet meer kunnen zetten. 10. Winnaar De speler met de hoogste totaalscore."}
#     ]
# }
#
# response = requests.post(url, json=data)
#
# print(response.status_code)
# print(response.text)
#
# json_response = response.json()
# print(json_response.get("answer"))