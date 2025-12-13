# obd_reader.py

import time
import obd
from car_model import AutomobileDigitalTwin

def run_obd_twin():
    connection = obd.OBD()  # auto-connect
    car = AutomobileDigitalTwin()
    car.start_engine()

    dt_s = 1.0

    cmd_speed = obd.commands.SPEED
    cmd_coolant = obd.commands.COOLANT_TEMP
    cmd_rpm = obd.commands.RPM

    while True:
        speed_resp = connection.query(cmd_speed)
        temp_resp = connection.query(cmd_coolant)
        rpm_resp = connection.query(cmd_rpm)

        if not speed_resp.is_null():
            car.speed_kmh = float(speed_resp.value.magnitude)
        if not temp_resp.is_null():
            car.engine_temp_c = float(temp_resp.value.magnitude)

        throttle = min(1.0, (rpm_resp.value.magnitude / 6000.0)) if not rpm_resp.is_null() else 0.3
        car.set_controls(throttle, 0.0)
        car.step(dt_s)

        status = car.get_status()
        print(
            f"OBD | v={status['speed_kmh']:5.1f} km/h | T={status['engine_temp_c']:5.1f} C | "
            f"health={status['engine_health']:.3f}"
        )

        time.sleep(dt_s)

if __name__ == "__main__":
    run_obd_twin()
