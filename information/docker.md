# Dockerfile Documentatie

Deze documentatie beschrijft de opbouw en werking van de Dockerfile voor de FastAPI-applicatie.  
Het doel is een betrouwbare, lichtgewicht en reproduceerbare containeromgeving te creëren.

---

## Doel

De Dockerfile bouwt een container die alle vereisten bevat om een FastAPI-toepassing te draaien.  
Hierdoor is de applicatie eenvoudig te deployen in verschillende omgevingen (lokaal, test, productie).

---

## Opbouw

### Basisimage

```
FROM python:3.13-slim
```

De `python:3.13-slim` image biedt een minimalistische en stabiele Python-omgeving, ideaal voor productiegebruik dankzij de kleine footprint.

---

### Werkdirectory

```
WORKDIR /code
```

- Definieert `/code` als standaardwerkdirectory.  
- Alle bestandsbewerkingen en commando’s verwijzen standaard naar deze map.

---

### Systeemafhankelijkheden

```
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*
```

- Installeert noodzakelijke bouwpakketten voor Python-libraries (zoals `psycopg2`).  
- Verwijdert cachebestanden om de uiteindelijke image kleiner te maken.

---

### Python-afhankelijkheden

```
COPY config/requirements.txt /code/config/requirements.txt
RUN pip install --no-cache-dir -r /code/config/requirements.txt
```

- Kopieert de `requirements.txt` naar de container.  
- Installeert alle benodigde Python-pakketten zonder caching.

---

### Applicatiecode

```
COPY app /code/app
```

- Kopieert de volledige `app`-map (broncode) naar de container.

---

### Volume voor logs

```
VOLUME /code/logs
```

- Maakt een persistent volume aan voor logbestanden (`/code/logs`).  
- Zorgt ervoor dat logs buiten de container toegankelijk blijven.

---

### Poort en omgeving

```
EXPOSE 8000
ENV PYTHONPATH=/code
```

- Maakt poort 8000 beschikbaar (standaard voor FastAPI met Uvicorn).  
- Stelt `PYTHONPATH` in voor correcte module-imports.

---

### Startcommando

```
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

- Start de FastAPI-applicatie via Uvicorn.  
- Luistert op alle netwerkinterfaces om externe verbindingen toe te laten.

---

## Gebruik

Container bouwen:

```
docker build -t my-fastapi-app .
```

Container starten:

```
docker run -p 8000:8000 -v ./logs:/code/logs my-fastapi-app
```

De applicatie is vervolgens bereikbaar via:  
`http://localhost:8000`

---

© 2025 – AI Engineering / FastAPI Deployment
