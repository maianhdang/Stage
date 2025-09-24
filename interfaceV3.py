import random
import csv
import time
from datetime import datetime, timedelta

# paramètres
ROWS = 3
COLS = 4
HUMIDITY_RANGES = [(30, 50), (50, 70), (70, 90)]  # par ligne
NUM_LUMINOSITY = 2
OUTPUT_FILE = "capteurs_data.csv"
STEP_MINUTES = 30  # intervalle entre mesures simulées
REAL_INTERVAL = 30  # secondes dans la vraie vie (simulation accélérée)


# Génération aléatoire mais réaliste de données
def generate_humid_temp_data(rows=ROWS, cols=COLS):
    data = []
    for r in range(rows):
        for c in range(cols):
            humidity = round(random.uniform(*HUMIDITY_RANGES[r]), 1)
            temperature = round(random.uniform(18, 30), 1)
            data.append({
                "id": f"HUMT_{r*cols+c+1:02}",
                "temperature": temperature,
                "humidity": humidity
            })
    return data

def generate_luminosity_data(n=NUM_LUMINOSITY):
    data = []
    for i in range(n):
        luminosity = round(random.uniform(100, 1000), 1)
        data.append({
            "id": f"LUM_{i+1:02}",
            "luminosity": luminosity
        })
    return data

#Récupération des données dans le fichier .csv
def write_header():
    with open(OUTPUT_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        # colonnes = date (timestamp) + tous les capteurs
        header = ["timestamp"]
        for r in range(ROWS*COLS):
            header += [f"HUMT_{r+1:02}_temp", f"HUMT_{r+1:02}_hum"]
        for i in range(NUM_LUMINOSITY):
            header += [f"LUM_{i+1:02}"]
        writer.writerow(header)

def append_data(timestamp, humid_temp, luminosity):
    with open(OUTPUT_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        row = [timestamp.strftime("%Y-%m-%d %H:%M:%S")]
        for sensor in humid_temp:
            row += [sensor["temperature"], sensor["humidity"]]
        for sensor in luminosity:
            row += [sensor["luminosity"]]
        writer.writerow(row)

#simulation
def simulate():
    write_header()
    # temps de départ = maintenant
    current_time = datetime.now()

    while True:
        humid_temp_data = generate_humid_temp_data()
        luminosity_data = generate_luminosity_data()
        append_data(current_time, humid_temp_data, luminosity_data)

        print(f"[{current_time}] données enregistrées")

        # avancer le temps simulé de 30 min
        current_time += timedelta(minutes=STEP_MINUTES)
        # attendre 30 secondes dans la vraie vie
        time.sleep(REAL_INTERVAL)

# -- EXECUTION --
if __name__ == "__main__":
    simulate()
