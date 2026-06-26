#!/usr/bin/env python3
"""
EMAP Sensor Simulator — Version Pure MQTT Hiérarchique.

Génère des données de pollution réalistes et les publie sur le sujet :
pollution/reading/ville/capteur
"""

import json
import logging
import random
import signal
import sys
import time
import uuid
import ssl
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

from config import (
    MQTT_HOST,
    MQTT_PASSWORD,
    MQTT_PORT,
    MQTT_USERNAME,
    PUBLISH_INTERVAL_SECONDS,
    SENSORS,
    TOPIC_PREFIX,
)

# Configuration du Logging
logging.basicConfig(
    level=logging.INFO, 
    format="%(asctime)s %(levelname)-8s %(message)s", 
    datefmt="%H:%M:%S"
)
logger = logging.getLogger("emap-simulator")

def _random(lo: float, hi: float, decimals: int = 3) -> float:
    return round(random.uniform(lo, hi), decimals)

def generate_reading(sensor_name: str) -> dict:
    """Génère des mesures environnementales réalistes."""
    return {
        "sensor":  sensor_name,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "pm25": _random(2.0, 80.0),
        "pm10": _random(5.0, 150.0),
        "no2":  _random(5.0, 120.0),
        "co":   _random(0.1, 5.0),
        "temperature": _random(15.0, 40.0, decimals=2),
        "humidity":    _random(20.0, 95.0, decimals=2),
    }

def build_topic(ville: str, capteur_id: str) -> str:
    """Construit le sujet au format : pollution/reading/ville/capteur"""
    # Nettoyage automatique pour s'assurer que le sujet reste au format URL/MQTT propre
    v = ville.lower().strip().replace(" ", "-")
    c = capteur_id.lower().strip().replace(" ", "-")
    return f"{TOPIC_PREFIX}/{v}/{c}"

def main() -> None:
    client_id = f"emap-simulator-{uuid.uuid4().hex[:8]}"
    client = mqtt.Client(
        client_id=client_id, 
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2
    )

    if MQTT_USERNAME:
        client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD or None)

    # Activation automatique du chiffrement TLS pour le port sécurisé 8883
    if int(MQTT_PORT) == 8883:
        logger.info("🔒 Connexion sécurisée TLS activée pour HiveMQ Cloud.")
        client.tls_set(cert_reqs=ssl.CERT_REQUIRED)

    # --- Callbacks ────────────────────────────────────────────────────────────
    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code == 0:
            logger.info("✅ Connecté au broker MQTT %s:%s", MQTT_HOST, MQTT_PORT)
        else:
            logger.error("❌ Connexion refusée (reason_code=%s)", reason_code)
            sys.exit(1)

    client.on_connect = on_connect

    # --- Connexion ────────────────────────────────────────────────────────────
    logger.info("🔌 Connexion à %s:%s …", MQTT_HOST, MQTT_PORT)
    client.connect(MQTT_HOST, int(MQTT_PORT), keepalive=60)
    client.loop_start()
    time.sleep(1.5)  # Pause pour stabiliser la connexion réseau

    # --- Arrêt propre ─────────────────────────────────────────────────────────
    def shutdown(signum, frame):
        logger.info("🛑 Arrêt propre du simulateur…")
        client.loop_stop()
        client.disconnect()
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    logger.info("📡 Début de la simulation en boucle (sans Flask).")
    logger.info("─" * 60)

    # --- Boucle principale de publication ─────────────────────────────────────
    while True:
        for sensor in SENSORS:
            topic = build_topic(sensor["ville"], sensor["name"])
            reading = generate_reading(sensor["name"])
            payload = json.dumps(reading, ensure_ascii=False)
            
            result = client.publish(topic, payload, qos=1)

            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                logger.info(
                    "📤 [%s] %-15s -> PM2.5=%5.1f | Topic: %s", 
                    sensor["ville"].upper(), sensor["name"], reading["pm25"], topic
                )
            else:
                logger.warning("⚠️ Échec d'envoi pour le capteur %s", sensor["name"])
                
        time.sleep(PUBLISH_INTERVAL_SECONDS)

if __name__ == "__main__":
    main()
