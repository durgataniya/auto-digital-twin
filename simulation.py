# simulation.py

import csv
import time
import matplotlib.pyplot as plt
from car_model import AutomobileDigitalTwin

CSV_PATH = "cardata.csv"

def run_simulation(real_time=False):
    car = AutomobileDigitalTwin()
    car.start_engine()

    dt_s = 0.5
    total_time_s = 600
    steps = int(total_time_s / dt_s)

    times = []
    speeds = []
    positions = []
    fuel_levels = []
    temps = []
    healths = []
    throttles = []
    brakes = []

    with open(CSV_PATH, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "time_s", "speed_kmh", "position_km",
            "fuel_percent", "engine_temp_c", "engine_health",
            "throttle", "brake"
        ])

        for i in range(steps):
            t = i * dt_s

            if t < 30:
                throttle = 0.7; brake = 0.0
            elif t < 120:
                throttle = 0.4; brake = 0.0
            elif t < 180:
                throttle = 0.3 if (i % 10 < 6) else 0.0
                brake    = 0.3 if (i % 10 >= 6) else 0.0
            elif t < 240:
                throttle = 0.5; brake = 0.0
            elif t < 420:
                throttle = 0.7; brake = 0.0
            else:
                throttle = 0.0; brake = 0.3

            car.set_controls(throttle, brake)
            car.step(dt_s)
            status = car.get_status()

            times.append(t)
            speeds.append(status["speed_kmh"])
            positions.append(status["position_km"])
            fuel_levels.append(status["fuel_percent"])
            temps.append(status["engine_temp_c"])
            healths.append(status["engine_health"])
            throttles.append(status["throttle"])
            brakes.append(status["brake"])

            writer.writerow([
                t,
                status["speed_kmh"],
                status["position_km"],
                status["fuel_percent"],
                status["engine_temp_c"],
                status["engine_health"],
                status["throttle"],
                status["brake"],
            ])

            print(
                f"t={t:5.1f}s | v={status['speed_kmh']:5.1f} km/h | "
                f"fuel={status['fuel_percent']:5.1f}% | T={status['engine_temp_c']:5.1f} C | "
                f"health={status['engine_health']:.3f}"
            )

            if real_time:
                time.sleep(dt_s)

            if not status["engine_running"] and status["fuel_level_l"] <= 0:
                print("Fuel depleted, stopping simulation.")
                break

    plot_results(times, speeds, fuel_levels, temps, healths, throttles, brakes)

def plot_results(times, speeds, fuel_levels, temps, healths, throttles, brakes):
    fig, axs = plt.subplots(4, 1, figsize=(10, 12), sharex=True)

    axs[0].plot(times, speeds, label="Speed (km/h)")
    axs[0].set_ylabel("Speed")
    axs[0].legend(); axs[0].grid(True)

    axs[1].plot(times, fuel_levels, label="Fuel (%)", color="green")
    axs[1].set_ylabel("Fuel %")
    axs[1].legend(); axs[1].grid(True)

    axs[2].plot(times, temps, label="Engine Temp (°C)", color="red")
    axs[2].plot(times, healths, label="Engine Health (0-1)", color="purple")
    axs[2].set_ylabel("Temp / Health")
    axs[2].legend(); axs[2].grid(True)

    axs[3].plot(times, throttles, label="Throttle", color="blue")
    axs[3].plot(times, brakes, label="Brake", color="orange")
    axs[3].set_ylabel("Controls"); axs[3].set_xlabel("Time (s)")
    axs[3].legend(); axs[3].grid(True)

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    run_simulation(real_time=False)
