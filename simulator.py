#!/usr/bin/env python3
"""
EMAP Sensor Simulator — version MQTT.

Remplace les anciennes requêtes HTTP POST /api/reading/ par des publications
MQTT sur le topic emap/reading/<sensor_id>.

Ce simulateur génère des lectures de pollution réalistes et les publie
sur le broker MQTT configuré, imitant le comportement de vrais capteurs IoT.

Usage :
    python simulator.py

Configuration via variables d'environnement ou config.py :
    MQTT_HOST, MQTT_PORT, EMAP_API_KEY, SENSOR_1_ID, SENSOR_2_ID …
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
    CITIES,
    TOPIC_PREFIX,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("emap-simulator")


# ── Génération des données ────────────────────────────────────────────────────

def _random(lo: float, hi: float, decimals: int = 3) -> float:
    return round(random.uniform(lo, hi), decimals)


def generate_reading(sensor_id: str, city_id: str) -> dict:
    """Génère une lecture environnementale simulée avec valeurs réalistes."""
    return {
        # Identification & authentification
        "city": city_id,
        "sensor":  sensor_id,
        # Horodatage UTC ISO-8601
        "timestamp": datetime.now(timezone.utc).isoformat(),
        # Données de pollution (µg/m³)
        "pm25": _random(2.0, 80.0),
        "pm10": _random(5.0, 150.0),
        "no2":  _random(5.0, 120.0),
        "co":   _random(0.1, 5.0),
        # Météo
        "temperature": _random(15.0, 40.0, decimals=2),
        "humidity":    _random(20.0, 95.0, decimals=2),
    }


# ── Client MQTT ───────────────────────────────────────────────────────────────

def build_topic(sensor_name: str, city_name: str) -> str:
    return f"{TOPIC_PREFIX}/{city_name}/{sensor_name}"


def main() -> None:
    client_id = f"emap-simulator-{uuid.uuid4().hex[:8]}"
    client = mqtt.Client(
        client_id=client_id,
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    )

    if MQTT_USERNAME:
        client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD or None)

    # ── SÉCURITÉ TLS POUR EMQX CLOUD (OBLIGATOIRE POUR LE PORT 8883) ──────────
    if int(MQTT_PORT) == 8883:
        logger.info("🔒 Activation du chiffrement TLS pour EMQX Cloud...")
        client.tls_set(cert_reqs=ssl.CERT_REQUIRED)

    # ── Callbacks ─────────────────────────────────────────────────────────────
    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code == 0:
            logger.info("✅ Connecté au broker %s:%s (client_id=%s)", MQTT_HOST, MQTT_PORT, client_id)
        else:
            logger.error("❌ Connexion refusée (reason_code=%s)", reason_code)
            sys.exit(1)

    def on_publish(client, userdata, mid, reason_code, properties):
        logger.debug("  ✓ message mid=%s acquitté", mid)

    client.on_connect = on_connect
    client.on_publish = on_publish

    # ── Connexion ─────────────────────────────────────────────────────────────
    logger.info("🔌 Connexion à %s:%s …", MQTT_HOST, MQTT_PORT)
    client.connect(MQTT_HOST, int(MQTT_PORT), keepalive=60) # Force le port en entier
    client.loop_start()
    time.sleep(1.5)  # attendre que la connexion soit établie
    
    # ── Arrêt propre ──────────────────────────────────────────────────────────
    def shutdown(signum, frame):
        logger.info("🛑 Arrêt du simulateur…")
        client.loop_stop()
        client.disconnect()
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    # ── Boucle de publication ─────────────────────────────────────────────────
    sensor_names = ", ".join(s["name"] for s in SENSORS)
    logger.info(
        "📡 Publication toutes les %.0fs | %d capteur(s) : %s",
        PUBLISH_INTERVAL_SECONDS, len(SENSORS), sensor_names,
    )
    logger.info("─" * 60)

    while True:
        for sensor, city in zip(SENSORS, CITIES):
            sensor_id = sensor["id"]
            sensor_name = sensor["name"]
            city_id = city["id"]
            city_name = city["name"]
            topic = build_topic(sensor_name, city_name)
            reading = generate_reading(sensor_id, city_id)
            payload = json.dumps(reading, ensure_ascii=False)

            result = client.publish(topic, payload, qos=1, retain=False)

            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                logger.info(
                    "📤  %-20s  PM2.5=%5.1f  PM10=%6.1f  NO2=%5.1f  CO=%5.1f  "
                    "Temp=%4.1f°C  Hum=%4.1f%%",
                    city["name"], sensor["name"], 
                    reading["pm25"], reading["pm10"], reading["no2"], reading["co"],
                    reading["temperature"], reading["humidity"], 
                )
            else:
                logger.warning(
                    "⚠️  Échec publication pour '%s' (rc=%s)", sensor["name"], result.rc
                )

        time.sleep(PUBLISH_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()