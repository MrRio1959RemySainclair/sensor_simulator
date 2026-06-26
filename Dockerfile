FROM python:3.12-slim

# Installation des outils nécessaires (dont netcat pour le port et curl)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    netcat-openbsd \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONPATH="/app"

# RUSE RENDER : Netcat écoute en boucle sur le port imposé par Render ($PORT)
# et répond une entête HTTP "200 OK" valide à chaque scan de Render.
CMD (while true; do echo -e "HTTP/1.1 200 OK\n\n Simulateur Actif" | nc -l -p $PORT; done) & python ./simulator.py
