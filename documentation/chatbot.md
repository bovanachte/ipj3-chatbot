# Chatbot Logica – Architectuur & Werking

## 1. Introductie

Deze documentatie beschrijft de **interne logica van de chatbot**:  
hoe gebruikersvragen worden verwerkt, hoe beslissingen worden genomen, en hoe verschillende functionaliteiten (regels, navigatie, aanbevelingen) worden aangestuurd.

**Doelgroep**
- Ontwikkelaars
- Maintainers

**Doel**
- Snel begrip van de chatbot flow
- Veilig aanpassen of uitbreiden van logica
- Betrouwbaar debuggen en testen

---

## 2. Architectuur Overzicht

### 2.1 Centrale Component: `ChatService`
De kern van de chatbotlogica is gecentraliseerd in `ChatService`.  
Deze service fungeert als orkestrator voor alle beslissingen en integraties.

**Verantwoordelijkheden**
- Routeren van vragen op basis van intent
- Samenstellen van context
- Aanroepen van repositories en externe services
- Promptconstructie en LLM-aanroep

---
### 2.2 Afhankelijke Componenten

| Component | Rol |
|---------|-----|
| `IntentDetector` | Detecteert gebruikersintentie |
| `GameDetector` | Bepaalt over welk spel de vraag gaat |
| `RulesRepository` | Retrieval van spelregels (RAG) |
| `NavRepository` | Retrieval van navigatie-informatie (RAG) |
| `RecommendationService` | Haalt game-aanbevelingen op |
| `Ollama LLM` | Genereert het uiteindelijke antwoord |

---

## 3. Workflow van een Chat Request

### 3.1 API Ingangspunt

**Endpoint**:
POST /api/chat

**Belangrijkste inputvelden**
- `question`
- `team_id`
- `game_name` (optioneel)
- `page_url` (optioneel)
- `history` (optioneel)
- `player_id` (optioneel)

---


### 3.2 Hoofdflow
User Input
→ Intent Detectie
→ Beslislogica
→ Specifieke Handler
→ Antwoord

**Stappen**
1. Ontvangst van de vraag via de API
2. Intent detectie
3. Toepassen van beslislogica
4. Afhandeling door een specifieke handler
5. Genereren en retourneren van het antwoord

---

## 4. Beslislogica & Algoritmes

### 4.1 Intent Detectie

De intent van de gebruiker wordt bepaald op basis van de vraag.

**Ondersteunde intents**
- `NAVIGATION`
- `GAME_RECOMMENDATION`
- `RULES` (default)

**Beslisregels**
- Navigatie: confidence > 0.5
- Game-aanbeveling: confidence > 0.5 én `player_id` aanwezig
- Anders: rules-flow

Deze drempels voorkomen foutieve routering bij onzekere intenten.

---

### 4.2 Game Detectie

Wanneer `game_name` niet expliciet is meegegeven:

1. Alle games voor het team worden opgehaald
2. `GameDetector` bepaalt het meest waarschijnlijke spel
3. Indien geen match wordt gevonden, vraagt de chatbot om verduidelijking

---

### 4.3 Rules Flow (RAG)

De standaardflow voor spelregelvragen:

Vraag
→ Embedding
→ Vector search (spelregels)
→ Context (top-k chunks)
→ Prompt
→ LLM

**Beslisregels**
- Geen beschikbare games → informeer gebruiker
- Geen relevante context → duidelijke fallback
- Cache hit → direct antwoord retourneren


### 4.4 Navigatie Flow

Voor navigatievragen: 

Vraag
→ Embedding
→ Vector search (site_navigation)
→ Prompt
→ LLM

Deze flow helpt gebruikers bij het vinden van pagina’s of functionaliteiten.

---

### 4.5 Recommendation Flow

Voor game-aanbevelingen:

player_id
→ Recommendation API
→ Lijst aanbevelingen
→ LLM samenvatting

Fallback bij lege resultaten:

> Sorry, I couldn't find any recommendations right now.

---

## 5. Context & State Management

### 5.1 Chat History

- Wordt door de client aangeleverd
- Alleen gebruikt als aanvullende context in de prompt
- Niet persistent opgeslagen

---

### 5.2 Page Context

- `page_url` wordt toegevoegd aan de prompt
- Geeft extra semantische context aan het LLM
- Heeft geen invloed op retrieval of caching

---

### 5.3 Stateless Ontwerp

De chatbot is **stateless**:
- Geen server-side sessies
- Volledig schaalbaar

**Caching**
- Embedding cache voor performance
- Response cache voor consistente antwoorden

---

---

## 6. Veelvoorkomende Problemen

| Probleem | Oorzaak | Oplossing |
|--------|--------|----------|
| Verkeerde intent | Lage confidence | Threshold aanpassen |
| Slechte antwoorden | Slechte context | Chunking verbeteren |
| Trage responses | Cache miss | Cache tuning |
| Verkeerde game | Detectie faalt | GameDetector verbeteren |

---

## 7. Samenvatting

De chatbotlogica is:
- Centraal georganiseerd
- Deterministisch tot aan LLM-generatie
- Uitbreidbaar en goed testbaar
- Geschikt voor langdurig onderhoud en doorontwikkeling