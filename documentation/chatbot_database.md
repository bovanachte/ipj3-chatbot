# Chatbot Database Documentatie

Deze documentatie beschrijft het **databaseontwerp, de implementatie en het gebruik** binnen de chatbot.  
Het is bedoeld voor ontwikkelaars en systeembeheerders om snel inzicht te krijgen in datamodellen, dataflows en onderhoudsprocedures.

---

## 1. Datamodel

De chatbot gebruikt een PostgreSQL database met de volgende kern-tabellen:

### 1.1 `game_rules`

Opslag van spelregel-chunks voor RAG retrieval.

| Kolom       | Type          | Beschrijving                          |
|-------------|---------------|---------------------------------------|
| id          | Integer, PK   | Unieke identifier voor de chunk       |
| team_id     | String, index | Identificeert het team                |
| game_name   | String, index | Naam van het spel                     |
| chunk_index | Integer       | Volgorde van de chunk binnen het spel |
| content     | Text          | Tekst van de chunk                    |
| embedding   | Vector(1024)  | Vector embedding van de chunk         |

**Constraints & Indexes:**
- `ix_game_rules_game_chunk` index op (`team_id`, `game_name`, `chunk_index`) voor snelle retrieval

---

### 1.2 `site_navigation`

Opslag van sitemap-pagina's voor navigatievragen.

| Kolom       | Type          | Beschrijving                            |
|-------------|---------------|-----------------------------------------|
| id          | Integer, PK   | Unieke identifier voor de pagina        |
| team_id     | String, index | Identificeert het team                  |
| chunk_index | Integer       | Volgorde van de chunk                   |
| content     | Text          | Geformatteerde RAG-tekst voor de pagina |
| embedding   | Vector(1024)  | Vector embedding van de pagina          |

---

### 1.3 `embedding_cache`

Caching van embedding-query's om herhaalde calls naar Ollama te vermijden.

| Kolom      | Type         | Beschrijving                                     |
|------------|--------------|--------------------------------------------------|
| query_hash | String, PK   | SHA256 hash van de genormaliseerde query + model |
| query_text | Text         | Oorspronkelijke tekst van de query               |
| embedding  | Vector(1024) | Embedding resultaat                              |
| model      | String       | Gebruikt embedding-model                         |
| created_at | TIMESTAMP    | Timestamp van creatie                            |

---

### 1.4 `response_cache`

Caching van LLM-antwoorden op vragen.

| Kolom        | Type              | Beschrijving                                        |
|--------------|-------------------|-----------------------------------------------------|
| cache_key    | String, PK        | SHA256 hash van team_id + vraag + context + model   |
| team_id      | String, index     | Team waarvoor de response geldt                     |
| question     | Text              | Vraag van de gebruiker                              |
| game_name    | String, optioneel | Specifiek spel (indien relevant)                    |
| context_hash | String            | SHA256 hash van context die gebruikt is voor de LLM |
| response     | Text              | LLM gegenereerd antwoord                            |
| model        | String            | Gebruikt LLM-model                                  |
| created_at   | TIMESTAMP         | Timestamp van creatie                               |

---

## 2. Dataflows

### 2.1 Opslag van gebruikersvragen en context

1. Gebruiker stelt een vraag via `/api/chat`
2. De chatbot bepaalt intentie (regels, navigatie, aanbevelingen)
3. Voor **RAG retrieval**:
   - Embedding van de vraag wordt gemaakt
   - Vector store (`game_rules` of `site_navigation`) wordt geraadpleegd
4. Context wordt gecombineerd met de vraag en eventueel chat history
5. LLM antwoord wordt gegenereerd
6. Antwoord wordt opgeslagen in `response_cache` voor toekomstige hergebruik

### 2.2 Ingestie

- Rules ingestie (`/ingest/rules`) → chunks in `game_rules`  
- Sitemap ingestie (`/ingest/sitemap`) → chunks in `site_navigation`  
- Embeddings worden opgeslagen in `embedding_cache` voor snelle retrieval  

---

## 3. Beveiliging & data privacy

- Database toegang via **gecontroleerde credentials** (POSTGRES_USER, POSTGRES_PASSWORD)  
- Alleen applicatie-servers mogen write-access hebben; read-access kan gelimiteerd worden  
- Sensitive data (zoals player_id) wordt niet direct in open tekst opgeslagen, enkel voor interne retrieval  
- Vector embeddings bevatten geen persoonlijke data  

---

## 4. Setup & onderhoud

### 4.1 Initialisatie

1. Installeer PostgreSQL
2. Configureer `.env`
3. Start de database en voer migraties uit (SQLAlchemy / Alembic)

### 4.2 Migraties
- Gebruik Alembic of SQLAlchemy `Base.metadata.create_all()`
- Houd versiebeheer bij voor schemawijzigingen

### 4.3 Backup & Store
- Regelmatige dumps via pg_dump of snapshots
- Test restore regelmatig in staging-omgeving

## 5. Troubleshooting

| Probleem                             | Mogelijke oorzaak                    | Oplossing                                               |
|--------------------------------------|--------------------------------------|---------------------------------------------------------|
| Verbinding met DB faalt              | Verkeerde credentials, poort of host | Controleer .env en firewall                             |
| Query is traag                       | Geen index op team_id / game_name    | Voeg index toe (IX_game_rules_game_chunk)               |
| Embedding / response niet opgeslagen | Transaction rollback of crash        | Controleer logs en commit/rollback procedures           |
| Cache wordt niet gebruikt            | SHA256 hash mismatch                 | Zorg dat query en context correct genormaliseerd worden |

## 6. Opmerkingen

- Alle vector embeddings gebruiken dimensie 1024, compatibel met gekozen Ollama embedding model (`mxbai-embed-large`)
- Response caching is essentieel om latency van LLM te minimaliseren
- Houd schema-documentatie up-to-date bij wijzigingen in het datamodel
