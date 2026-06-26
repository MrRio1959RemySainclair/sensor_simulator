import os

# ── MQTT Broker ────────────────────────────────────────────────────────────────
MQTT_HOST     = os.getenv("MQTT_HOST",     "localhost")
MQTT_PORT     = int(os.getenv("MQTT_PORT", "8883"))
MQTT_USERNAME = os.getenv("MQTT_USERNAME", "")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "")

# ── Topic MQTT ─────────────────────────────────────────────────────────────────
# Nouveau préfixe par défaut pour correspondre à votre demande
TOPIC_PREFIX = os.getenv("MQTT_TOPIC_PREFIX", "pollution/reading")

# ── Capteurs et Villes — Chargement dynamique lié ─────────────────────────────
# Lit automatiquement SENSOR_1_ID, SENSOR_1_NAME, SENSOR_1_VILLE dans votre .env
SENSORS = []
i = 1
while True:
    sensor_id = os.getenv(f"SENSOR_{i}_ID", "").strip()
    if not sensor_id:
        break  # plus de capteur trouvé → on arrête la boucle
        
    # Lecture des informations du capteur et de sa ville associée
    SENSORS.append({
        "id":    sensor_id,
        "name":  os.getenv(f"SENSOR_{i}_NAME", f"Capteur {i}"),
        "ville": os.getenv(f"SENSOR_{i}_VILLE", "ville-inconnue").strip()
    })
    i += 1

# Fallback si aucune variable n'est définie dans votre environnement (.env)
if not SENSORS:
    SENSORS = [
        {"id": "capteur-alpha", "name": "Capteur Alpha", "ville": "Paris"},
        {"id": "capteur-beta",  "name": "Capteur Beta",  "ville": "Lyon"},
    ]

# ── Fréquence de publication ───────────────────────────────────────────────────
PUBLISH_INTERVAL_SECONDS = float(os.getenv("PUBLISH_INTERVAL", "900"))
