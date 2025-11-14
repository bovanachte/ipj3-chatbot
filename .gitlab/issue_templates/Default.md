## Gedetailleerde omschrijving
**Als** een AI-Speler 
**Wil** ik een gameState ontvangen 
**Zodat** ik [Algoritme] kan toepassen om de best mogelijke zet te bepalen.

## Aanpassingen aan het domeinmodel
* Nieuwe klassen: 
* Aangepaste klassen: 

---
## API-Contract
* Endpoint: POST /api/v1/game/move/tictactoe
* Authenticatie vereist?
* Request Body (JSON):
    ```
        {
         "boardDimensions": [3, 3],
         "boardState": [
           ["X", "O", "X"],
           ["O", "X", "O"],
           ["O", " ", " "]
         ],
         "currentPlayer": "X",
         "turnNumber": 8,
         "remainingTime": null,
         "legalActions": ["C2", "C3"],
         "isInProgress": true,
         "currentPoints": 0,
         "outcome": null,
         "rewards": null
        }
    ```
* Success Response (JSON):
    ```
      {
        "move": "C3"
      }   
    ```


---

## Taken
* API & Setup:
    * [ ] API endpoint aanmaken
    * [ ] Request/Response datamodellen definiëren
    * [ ] Keycloak-beveiliging implementeren voor dit endpoint. 

* Kernlogica:
    * [ ] [Algoritme] implementeren
    * [ ] Kernlogica koppelen aan het API endpoint

* Data & Logging:
    * [ ] AI-prestaties loggen naar de database (bv. gekozen zet, win/verlies)

* Testing & DevOps:
    * [ ] Unit tests schrijven voor de kernlogica/algoritme 
    * [ ] Integratietest schrijven voor de API-call
    * [ ] API-documentatie bijwerken
    * [ ] CI/CD-pipeline valideren voor deze service

---

## Acceptatiecriteria

```
Background:
  Given de AI-service draait
  And de service is geauthenticeerd via Keycloak

Scenario: De AI-speler kiest een winnende zet
  Given de AI-service ontvangt de volgende Tic-Tac-Toe 'gameState' op 'POST /api/v1/game/move':
    """
    {
      "boardState": [
        ["X", "O", "X"],
        ["O", "X", "O"],
        ["O", " ", " "]
      ],
      "currentPlayer": "X",
      "legalActions": ["C2", "C3"]
    }
    """
  When de AI-service de zet berekent
  Then de service stuurt een '200 OK' response terug
  And de response body bevat de winnende zet:
    """
    {
      "move": "C3"
    }
    """


Scenario: De AI-speler blokkeert een tegenstander
  Given de AI-service ontvangt de volgende 'gameState' ...
  When ...
  Then ...

```
