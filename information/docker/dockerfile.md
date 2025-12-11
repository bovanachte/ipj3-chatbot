# Dockerfile — FastAPI Application

## Overzicht

Deze Dockerfile definieert de containerconfiguratie voor de **FastAPI-service** binnen het AI-platform.  
De container is gebouwd op de lichte **Python 3.13-slim** image en richt zich op:

- Efficiënte installatie en snelle buildtijden via layer caching.  
- Gebruik van minimale dependencies voor een kleine footprint.  
- Naadloze compatibiliteit met Uvicorn/FastAPI.  
- Eenvoudig beheer van logging en omgevingsvariabelen.

---

## Basisconfiguratie

```
FROM python:3.13-slim
WORKDIR /code
```

**Toelichting:**
- De **python:3.13-slim** image biedt een minimalistische en stabiele basis voor productie.  
- De `WORKDIR`-instructie bepaalt `/code` als standaardwerkdirectory voor alle volgende commando’s.

---

## Systeemafhankelijkheden

```
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*
```

**Toelichting:**
- Installeert minimale systeemtools:
  - **gcc**: vereist voor libraries met native extensies.  
  - **libpq-dev**: noodzakelijk voor PostgreSQL-ondersteuning (zoals `psycopg2`).  
- De `rm -rf` verwijdert de APT-cache om de image compact te houden.

---

## Python dependencies

```
COPY config/requirements.txt /code/config/requirements.txt
RUN pip install --no-cache-dir -r /code/config/requirements.txt
```

**Toelichting:**
- Kopieert de `requirements.txt` vanuit de `config` map om Docker’s layer caching te benutten.  
- Installeert alle vereiste Python-pakketten via `pip`, zonder caching om image omvang te beperken.

---

## Applicatiecode en logging

```
COPY app /code/app
VOLUME /code/logs
```

**Toelichting:**
- Kopieert de volledige `app`-map met broncode naar `/code/app`.  
- Richt een volume in voor de logmap (`/code/logs`), zodat logbestanden persistent zijn bij container herstarten.

---

## Poorten en omgevingsvariabelen

```
EXPOSE 8000
ENV PYTHONPATH=/code
```

**Toelichting:**
- **EXPOSE 8000**: maakt de standaardpoort van de API toegankelijk.  
- **PYTHONPATH**: zorgt ervoor dat Python-modules in `/code` correct worden geïmporteerd binnen de runtime-omgeving.

---

## Startcommando

```
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Toelichting:**
- Start de applicatie via **Uvicorn**, de aanbevolen ASGI-server voor FastAPI.  
- Luistert op alle netwerkinterfaces (`0.0.0.0`) zodat externe clients verbinding kunnen maken.  
- Poort **8000** is standaard voor FastAPI-implementaties.

---

## Samenvatting van buildstappen

| Stap | Beschrijving | Optimalisatie |
|------|---------------|----------------|
| 1 | Basisimage laden (`python:3.13-slim`) | Lichtgewicht, stabiel |
| 2 | Installeren van systeemafhankelijkheden | Minimale, noodzakelijke toolset |
| 3 | Kopiëren en installeren van requirements | Snellere builds door layer caching |
| 4 | Kopiëren van applicatiecode | Scheiding tussen code en dependencies |
| 5 | Configureren van logvolume | Persistente logging bij runtime |
| 6 | Exposeren van poort en runtimeconfiguratie | Eenvoudig netwerkbeheer |
| 7 | Opstarten met Uvicorn | Productieklare ASGI-server |

---

## Build & Run

**Image bouwen:**
```
docker build -t fastapi-service:latest .
```

**Container starten:**
```
docker run -p 8000:8000 -v ./logs:/code/logs fastapi-service:latest
```

**Toegang via browser of API-client:**
```
http://localhost:8000
```

---

**Auteur:**  
IntegratieProject_J3 Development Team  
© 2025 — Alle rechten voorbehouden
