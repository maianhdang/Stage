import time
import csv
import pandas as pd
import RPi.GPIO as GPIO
from datetime import datetime

# ---------------- Configuration ----------------
CSV_FILE = "capteurs_data.csv"
LOG_FILE = "irrigation_log.csv"

PUMP_PIN = 17  # GPIO connecté au relais 
GPIO.setmode(GPIO.BCM)
GPIO.setup(PUMP_PIN, GPIO.OUT)
GPIO.output(PUMP_PIN, GPIO.LOW)

# Seuils et paramètres
SEUIL_BAS = 45.0   # déclenche irrigation si < 45 %
SEUIL_HAUT = 55.0  # arrêt humidité > 55 %
MAX_PUMP_DURATION = 15  # durée max d'activation (secondes)
MIN_TIME_BETWEEN = 60 * 30  # délai mini entre deux irrigations (30 min)

# dictionnaire pour mémoriser dernière irrigation par capteur
last_pump_times = {f"HUMT_{i+1:02}": 0 for i in range(12)}

# Lecture des données de capteurs
def read_last_data():
    """Lit la dernière ligne du CSV et renvoie dictionnaire capteurs"""
    df = pd.read_csv(CSV_FILE)
    last = df.iloc[-1]
    sensors = {}
    for i in range(12):
        temp = float(last[f"HUMT_{i+1:02}_temp"])
        hum = float(last[f"HUMT_{i+1:02}_hum"])
        sensors[f"HUMT_{i+1:02}"] = {"temp": temp, "hum": hum}
    return sensors

#Activation de la pompe
def pump_on(duration_s):
    """Active la pompe pendant X secondes"""
    GPIO.output(PUMP_PIN, GPIO.HIGH)
    time.sleep(duration_s)
    GPIO.output(PUMP_PIN, GPIO.LOW)

def log_action(sensor_id, humidity, duration):
    """Écrit une ligne dans le log CSV"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([now, sensor_id, humidity, duration])

def init_log():
    """Créer le fichier de log avec entête"""
    with open(LOG_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "capteur", "humidity", "duration"])

# EXECUTION
def main_loop():
    init_log()
    while True:
        try:
            sensors = read_last_data()
            now = time.time()

            for sensor_id, values in sensors.items():
                hum = values["hum"]
                last_time = last_pump_times[sensor_id]

                if hum < SEUIL_BAS and (now - last_time) > MIN_TIME_BETWEEN:
                    # durée proportionnelle au déficit/débit
                    deficit = SEUIL_BAS - hum
                    duration = min(MAX_PUMP_DURATION, max(3, deficit * 0.5))

                    print(f"[{sensor_id}] Humidité {hum:.1f}% < seuil {SEUIL_BAS} → activation {duration:.1f}s")
                    pump_on(duration)
                    log_action(sensor_id, hum, duration)
                    last_pump_times[sensor_id] = now

                elif hum > SEUIL_HAUT:
                    print(f"[{sensor_id}] Humidité {hum:.1f}% > {SEUIL_HAUT} → pas d’arrosage")
                else:
                    print(f"[{sensor_id}] Humidité {hum:.1f}% (zone neutre)")

        except Exception as e:
            print("Erreur :", e)

        # Attente avant prochaine lecture (30x60sec)
        time.sleep(30 * 60)

# lancement
if __name__ == "__main__":
    try:
        main_loop()
    finally:
        GPIO.cleanup()
