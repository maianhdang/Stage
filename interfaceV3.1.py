import tkinter as tk
import pandas as pd

# paramètres
ROWS = 6
COLS = 2
NUM_LUMINOSITY = 2
#Fichier où seront stockées les données
CSV_FILE = "capteurs_data.csv"


def humidity_to_color(humidity):
    # Normalisation entre 0 et 1 (0% → rouge, 100% → vert)
    norm = max(0, min(humidity / 100.0, 1.0))

    if norm < 0.5:
        # rouge (255,0,0) -> jaune (255,255,0)
        ratio = norm / 0.5
        r = 255
        g = int(255 * ratio)
        b = 0
    else:
        # jaune (255,255,0) -> vert (0,255,0)
        ratio = (norm - 0.5) / 0.5
        r = int(255 * (1 - ratio))
        g = 255
        b = 0

    return f"#{r:02x}{g:02x}{b:02x}"


def luminosity_to_color(lux):
    norm = (lux - 100) / 900
    norm = max(0, min(norm, 1))
    gray = int(norm * 255)
    return f"#{gray:02x}{gray:02x}{gray:02x}"

# Récupération de la dernière ligne du .csv
def read_last_data():
    df = pd.read_csv(CSV_FILE)
    last = df.iloc[-1]  # dernière ligne
    sensors = {"humid_temp": [], "luminosity": []}

    # capteurs humidité/température
    for i in range(ROWS*COLS):
        temp = last[f"HUMT_{i+1:02}_temp"]
        hum = last[f"HUMT_{i+1:02}_hum"]
        sensors["humid_temp"].append({
            "id": f"HUMT_{i+1:02}",
            "temperature": temp,
            "humidity": hum
        })

    # capteurs luminosité
    for i in range(NUM_LUMINOSITY):
        lum = last[f"LUM_{i+1:02}"]
        sensors["luminosity"].append({
            "id": f"LUM_{i+1:02}",
            "luminosity": lum
        })

    return sensors

# Interface (GUI)
def create_gui(sensor_data):
    root = tk.Tk()
    root.title("Dernières données capteurs")

    # Mise en forme
    vignette_w, vignette_h = 80, 60
    padding = 6
    total_w = COLS * (vignette_w + padding*2)
    total_h = (ROWS+1) * (vignette_h + padding*2)

    #centrage fenêtre
    screen_w = root.winfo_screenwidth()
    screen_h = root.winfo_screenheight()
    x = (screen_w - total_w) // 2
    y = (screen_h - total_h) // 2
    root.geometry(f"{total_w}x{total_h}+{x}+{y}")

    # humidité/température
    for idx, sensor in enumerate(sensor_data["humid_temp"]):
        row = idx // COLS
        col = idx % COLS
        color = humidity_to_color(sensor["humidity"])

        frame = tk.Frame(root, width=vignette_w, height=vignette_h, bg=color, bd=1, relief="solid")
        frame.grid(row=row, column=col, padx=padding, pady=padding)
        frame.grid_propagate(False)  # garder taille fixe

        txt = f"{sensor['id']}\n🌡 {sensor['temperature']}°C\n💧 {sensor['humidity']}%"
        label = tk.Label(frame, text=txt, bg=color, fg="black", font=("Arial", 7))
        label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    # luminosité en dessous
    for idx, sensor in enumerate(sensor_data["luminosity"]):
        color = luminosity_to_color(sensor["luminosity"])

        frame = tk.Frame(root, width=vignette_w, height=vignette_h, bg=color, bd=1, relief="solid")
        frame.grid(row=ROWS, column=idx, padx=padding, pady=padding)
        frame.grid_propagate(False)

        txt = f"{sensor['id']}\n💡 {sensor['luminosity']} lux"
        label = tk.Label(frame, text=txt, bg=color, fg="black", font=("Arial", 7))
        label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    root.mainloop()

# --- EXECUTION ---
if __name__ == "__main__":
    sensors = read_last_data()
    create_gui(sensors)
