# RAG & LLM Architectuur – Chatbot Documentatie

## 1. Introductie

**Doelgroep**
- Backend developers
- AI / ML engineers
- Platform engineers

**Doelen**
- Begrijpen hoe RAG en LLM samenwerken
- Inzicht krijgen in configuratie en tuning
- Handvatten bieden voor troubleshooting en optimalisatie
- Onderhoud en doorontwikkeling ondersteunen

---

## 2. Basisprincipes

### 2.1 Large Language Model (LLM)

Het LLM is verantwoordelijk voor:
- Het genereren van natuurlijke taalantwoorden
- Het volgen van instructies in prompts
- Het samenvatten en herformuleren van context

**Gebruikt model**
- **Ollama**
- **Model:** `gemma3:1b`

Het model genereert geen kennis zelfstandig, maar baseert zich volledig op de aangeleverde context.

---

### 2.2 Retrieval-Augmented Generation (RAG)

RAG combineert:
1. **Retrieval** – relevante informatie ophalen uit een externe kennisbron
2. **Generation** – een LLM gebruiken om op basis van die informatie een antwoord te formuleren

Binnen deze chatbot:
- Spelregels en navigatiecontent worden opgeslagen als vector embeddings
- Bij een vraag worden semantisch vergelijkbare chunks opgehaald
- Deze chunks worden als *source of truth* aan het LLM meegegeven

Dit voorkomt:
- Hallucinaties
- Verouderde of foutieve antwoorden
- Hardcoding van kennis in prompts

---

### 2.3 Waarom RAG in deze chatbot?

- Spelregels zijn **dynamisch en team-specifiek**
- Content kan via PDF, TXT of sitemap worden geüpdatet
- Meerdere use-cases (rules, navigation, recommendations)
- Lage latency en controle over antwoorden

---

## 3. Architectuur Overzicht

### 3.1 Opslag

- **PostgreSQL + pgvector**
- Tabellen:
  - `game_rules` – spelregels
  - `site_navigation` – sitemap navigatie
  - `embedding_cache` – embedding cache
  - `response_cache` – response cache

---

## 4. RAG + LLM Workflow

### 4.1 Ingestie (Rules & Sitemap)

De ingestie-fase is verantwoordelijk voor het voorbereiden van data voor Retrieval-Augmented Generation (RAG). Tijdens deze fase worden documenten en website-informatie omgezet naar embeddings en opgeslagen in de vector store.

---
### Rules ingestie

Rules ingestie wordt gebruikt om spelregels beschikbaar te maken voor semantische retrieval tijdens chat-interacties.

#### API Endpoint

POST /api/ingest/rules

#### Request (multipart/form-data)

| Parameter | Type | Verplicht | Beschrijving |
|----------|------|-----------|--------------|
| team_id | string | ja | Identificeert het team |
| game_name | string | ja | Naam van het spel |
| file | file (.txt / .pdf) | ja | Spelregelbestand |

Ondersteunde bestandstypes:
- .txt  
- .pdf  

Andere bestandstypes resulteren in een 400 Bad Request.

---

#### Ingestie Workflow (Rules)

1. Bestand wordt geüpload via het endpoint `/ingest/rules`
2. Bestand wordt gelezen:
   - `.txt`: UTF-8 decode
   - `.pdf`: tekstextractie per pagina
3. Tekst wordt gevalideerd (mag niet leeg zijn)
4. Tekstverwerking:
   - Normalisatie
   - Semantische chunking
5. Voor elke chunk:
   - Embedding generatie via het Ollama embedding model
   - Opslag in de vector store met metadata:
     - team_id
     - game_name
6. Het aantal opgeslagen chunks wordt geretourneerd

---

#### Voorbeeld Response

```json
{
  "team_id": "123",
  "game_name": "chess",
  "chunks_stored": 42
}
```

### Sitemap ingestie

Sitemap ingestie maakt navigatie-informatie van een website beschikbaar voor RAG, zodat de chatbot gebruikers kan helpen bij het vinden van pagina’s en functionaliteiten.

#### API Endpoint

POST /api/ingest/sitemap

#### Request (JSON body)
```json
{
  "team_id": "123",
  "sitemap_url": "https://example.com/sitemap.xml"
}
```

| Parameter   | Type               | Verplicht | Beschrijving                   |
|-------------|--------------------|-----------|--------------------------------|
| team_id     | string             | ja | Team waarvoor de sitemap geldt |
| sitemap_url | HttpUrl            | ja | URL naar de sitemap XML        |

---

#### Ingestie Workflow (Sitemap)

1. Sitemap XML wordt opgehaald vanaf `sitemap_url`
2. URLs worden geëxtraheerd uit de sitemap
3. Elke URL wordt omgezet naar een NavigationItem
4. Pagina-inhoud wordt:
   - Geformatteerd naar RAG-geschikte tekst
   - Verrijkt met metadata (team_id, url)
5. Voor elke pagina:
   - Embedding generatie
   - Opslag in de vector store per team

---

###  Relatie met Chat Workflow
De geïngeste data wordt gebruikt door het chat-endpoint:

POST /api/chat

- Rules ingestie ondersteunt spelregelvragen (RAG rules flow)
- Sitemap ingestie ondersteunt navigatievragen (RAG navigation flow)

Tijdens runtime doet de chatbot uitsluitend:

- Embedding van de gebruikersvraag
- Semantische retrieval van vooraf geïngeste content

Geen parsing of ingestie vindt plaats tijdens chat-interacties, wat zorgt voor snelle en schaalbare responses.


### 4.2 Semantisch Chunking

Chunking gebeurt **inhoudelijk**, niet alleen op lengte:

- SpaCy sentence splitting
- Sliding sentence windows
- Cosine similarity tussen embeddings
- Breakpoints bij lage semantische samenhang
- Token-based refinement

**Belangrijke parameters**
- `max_tokens`: 180
- `min_tokens`: 40
- `sentence_window`: 2
- `breakpoint_percentile_threshold`: 0.95

---

### 4.3 Query Processing

1. User stelt een vraag
2. Intent wordt gedetecteerd:
   - Navigation
   - Game recommendation
   - Rules (default)
3. Bij rules:
   - Game wordt gedetecteerd of expliciet gebruikt
   - Embedding van de vraag wordt gegenereerd
   - Top-K relevante chunks worden opgehaald (`top_k = 3`)

---


### 4.4 Prompt Constructie

De prompt bestaat uit:

- System role & gedragsregels
- Pagina context (optioneel)
- Chat history
- User question
- Retrieved rules (RAG context)

**Belangrijke promptregels**
- Gebruik regels als *source of truth*
- Niet hallucineren
- Korte, duidelijke antwoorden
- Chatvriendelijke toon

---

### 4.5 Response Generatie

- Prompt wordt naar Ollama gestuurd
- Model: `gemma3:1b`
- Streaming uitgeschakeld
- Resultaat wordt:
  - Teruggegeven aan gebruiker
  - Gecached voor hergebruik

---

## 5. Modellen, API’s & Configuratie

### 5.1 LLM

| Instelling | Waarde |
|-----------|-------|
| Provider | Ollama |
| Model | gemma3:1b |
| Endpoint | `/api/generate` |
| Timeout | 120s |

---

### 5.2 Embeddings

| Instelling | Waarde |
|----------|-------|
| Model | `mxbai-embed-large` |
| Dimensie | 1024 |
| Opslag | pgvector |
| Cache | Ja |

---

### 5.3 Vector Retrieval

- Cosine distance (`<=>`)
- PostgreSQL `pgvector`
- Top-K = 3
- Team- en game-scoped

---

### 5.4 Applicatie-instellingen (`settings.py`)

Alle configuratie van de RAG- en LLM-pipeline wordt centraal beheerd via `settings.py`.  
Instellingen worden geladen vanuit omgevingsvariabelen (`.env`) met veilige defaults voor lokale ontwikkeling.

---
#### 5.4.1 Logging

| Variabele | Default | Beschrijving |
|---------|--------|-------------|
| `LOG_LEVEL` | `DEBUG` | Bepaalt het logniveau van de applicatie |

**Aanbevelingen**
- Gebruik `DEBUG` voor lokale ontwikkeling
- Gebruik `INFO` of `WARNING` in productie
- Vermijd `DEBUG` in productie vanwege gevoelige prompt- en contextinformatie

---

#### 5.4.2 Database (PostgreSQL + pgvector)

| Variabele | Default | Beschrijving |
|---------|--------|-------------|
| `POSTGRES_USER` | `user` | Database gebruiker |
| `POSTGRES_PASSWORD` | `password` | Database wachtwoord |
| `POSTGRES_HOST` | `localhost` | Database host |
| `POSTGRES_PORT` | `5432` | Database poort |
| `POSTGRES_DB` | `postgres` | Database naam |
| `DATABASE_URL` | – | Samengestelde connection string |

**Gebruik binnen RAG**
- Opslag van rule- en navigatiechunks
- Vector similarity search via `pgvector`
- Embedding- en response caching

**Belangrijk**
- De database moet de `pgvector` extensie ondersteunen
- Embedding dimensie **moet matchen** met het embedding model (1024)

---

#### 5.4.3 Externe Microservices

| Variabele | Default | Beschrijving |
|---------|--------|-------------|
| `RECOMMENDATION_API_URL` | `http://localhost:8002` | Endpoint voor game recommendations |

Deze service wordt gebruikt wanneer de intent wordt herkend als:
- `GAME_RECOMMENDATION`

---

#### 5.4.4 Ollama – LLM & Embeddings

| Variabele | Default | Beschrijving |
|---------|--------|-------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server endpoint |
| `OLLAMA_EMBED_MODEL` | `mxbai-embed-large` | Embedding model |
| `OLLAMA_MODEL` | `gemma3:1b` | LLM voor tekstgeneratie |

---

#### Embedding Model (`OLLAMA_EMBED_MODEL`)

- **Model:** `mxbai-embed-large`
- **Vector dimensie:** 1024
- Gebruikt voor:
  - Rules retrieval
  - Navigation retrieval
  - Semantisch chunking

**Let op**
Als het embedding model wijzigt:
- Moet de database embedding-dimensie worden aangepast
- Moeten alle embeddings opnieuw gegenereerd worden

---

#### LLM Model (`OLLAMA_MODEL`)

- **Model:** `gemma3:1b`
- Lokaal gehost via Ollama
- Gebruikt voor:
  - Antwoordgeneratie
  - Samenvatten en herformuleren
  - Conversatiestijl

**Eigenschappen**
- Lichtgewicht model → lage latency
- Beperkte context window → afhankelijk van compacte RAG-context
- Sterk afhankelijk van duidelijke prompt-instructies

---

## 6. Performance & Betrouwbaarheid

### 6.1 Best Practices

- **Embedding cache** voorkomt dubbele berekeningen
- **Response cache** voorkomt herhaald LLM-gebruik
- Beperk `top_k` om promptgrootte te beheersen
- Gebruik semantische chunking i.p.v. vaste chunk sizes

---

### 6.2 Schaalbaarheid

- Stateless API
- Database-gebaseerde caching
- Model lokaal via Ollama → lage latency

---

## 7. Troubleshooting & Veelvoorkomende Issues

### Slechte of vage antwoorden
**Oorzaken**
- Te weinig relevante chunks
- Slechte chunking
- Onduidelijke vraag

**Oplossingen**
- Verhoog `top_k`
- Verlaag chunk size
- Verbeter ingestiebron

---

### Hallucinaties
**Oorzaken**
- Context ontbreekt
- Prompt te permissief

**Oplossingen**
- Strengere promptregels
- Check of context leeg is
- Fallback message gebruiken

---

### Trage responses
**Oorzaken**
- Geen cache hit
- Groot prompt
- Embedding cold start

**Oplossingen**
- Cache warm houden
- Chunk sizes verkleinen
- Timeouts monitoren

---

### Geen rules gevonden
**Oorzaken**
- Verkeerd game gedetecteerd
- Geen ingestie uitgevoerd

**Oplossingen**
- Game expliciet vragen
- Ingestie controleren

---

## 8. Onderhoud & Updates

### 8.1 Model Updates
- Controleer embedding dimensies
- Rebuild embeddings indien nodig
- Update prompt instructies

### 8.2 Data Updates
- Oude rules worden per game verwijderd
- Nieuwe ingestie vervangt bestaande content

### 8.3 Documentatie
- Update dit document bij:
  - Modelwissels
  - Chunking-strategie wijzigingen
  - Prompt-aanpassingen

---

## 9. Samenvatting

Deze chatbot gebruikt een **strikt gecontroleerde RAG-architectuur** waarbij:
- Alle antwoorden herleidbaar zijn tot brondata
- Hallucinaties actief worden voorkomen
- Performance wordt geoptimaliseerd via caching
- Meerdere use-cases in één pipeline samenkomen

Dit maakt het systeem robuust, onderhoudbaar en uitbreidbaar.