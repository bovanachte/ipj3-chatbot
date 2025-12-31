# import requests
#
# url = "http://localhost:8001/api/ingest/rules"
# #
# file_path = "../rules/Blokus - spelregels (1).pdf"
#
# with open(file_path, "rb") as f:
#     files = {
#         "file": (file_path, f, "text/plain")
#     }
#     data = {
#         "team_id": "18",
#         "game_name": "Blokus"
#     }
#
#     response = requests.post(url, data=data, files=files)
#
# print("Status:", response.status_code)
# print("Response:", response.text)
