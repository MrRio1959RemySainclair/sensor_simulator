import os

# ── MQTT Broker ────────────────────────────────────────────────────────────────
MQTT_HOST     = os.getenv("MQTT_HOST",     "localhost")
MQTT_PORT     = int(os.getenv("MQTT_PORT", "8883"))
MQTT_USERNAME = os.getenv("MQTT_USERNAME", "")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "")

# ── Authentification EMAP ──────────────────────────────────────────────────────
API_KEY = os.getenv("EMAP_API_KEY", "REMPLACEZ_PAR_VOTRE_CLE_API")

# ── Topic MQTT ─────────────────────────────────────────────────────────────────
TOPIC_PREFIX = os.getenv("MQTT_TOPIC_PREFIX", "emap/reading")

# ── Capteurs — chargement dynamique ───────────────────────────────────────────
# Lit automatiquement SENSOR_1_*, SENSOR_2_*, SENSOR_3_*, SENSOR_N_*
# Ajoute autant de capteurs que tu veux dans .env, sans modifier ce fichier.
SENSORS = []
CITIES = []
i = 1
while True:
    sensor_id = os.getenv(f"SENSOR_{i}_ID", "").strip()
    city_id = os.getenv(f"CITIES_{i}_ID", "").strip()
    if not sensor_id:
        break  # plus de capteur trouvé → on arrête
    SENSORS.append({
        "id":   sensor_id,
        "name": os.getenv(f"SENSOR_{i}_NAME", f"Capteur {i}"),
    })
    if not city_id:
        break  # plus de capteur trouvé → on arrête
    CITIES.append({
        "id":   city_id,
        "name": os.getenv(f"CITIES_{i}_NAME", f"Capteur {i}"),
    })
    i += 1

if not SENSORS:
    # Fallback si aucune variable définie
    SENSORS = [
        {"id": "00000000-0000-0000-0000-000000000001", "name": "Capteur Alpha"},
        {"id": "00000000-0000-0000-0000-000000000002", "name": "Capteur Beta"},
    ]

if not CITIES:
    # Fallback si aucune variable définie
    CITIES = [
        {"id": "00000000-0000-0000-0000-000000000001", "name": "Ville Alpha"},
        {"id": "00000000-0000-0000-0000-000000000002", "name": "Ville Beta"},
    ]

# ── Fréquence de publication ───────────────────────────────────────────────────
PUBLISH_INTERVAL_SECONDS = float(os.getenv("PUBLISH_INTERVAL", "900"))