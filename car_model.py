import math

class AutomobileDigitalTwin:
    def __init__(
        self,
        mass_kg=1300.0,
        max_engine_power_kw=80.0,
        fuel_tank_l=50.0,
        idle_temp_c=70.0,
        max_temp_c=120.0,
    ):
        # Vehicle parameters
        self.mass_kg = mass_kg
        self.max_engine_power_kw = max_engine_power_kw
        self.fuel_tank_l = fuel_tank_l
        self.idle_temp_c = idle_temp_c
        self.max_temp_c = max_temp_c

        # State variables
        self.speed_kmh = 0.0
        self.position_km = 0.0
        self.fuel_level_l = fuel_tank_l
        self.engine_temp_c = idle_temp_c
        self.engine_running = False
        self.engine_health = 1.0  # 1.0 = perfect, 0.0 = failed

        # Internal
        self._last_throttle = 0.0
        self._last_brake = 0.0

    def start_engine(self):
        if self.fuel_level_l > 0 and self.engine_health > 0:
            self.engine_running = True
            print("Engine started.")
        else:
            print("Cannot start engine: no fuel or engine failed.")

    def stop_engine(self):
        self.engine_running = False
        self._last_throttle = 0.0
        self._last_brake = 0.0
        print("Engine stopped.")

    def set_controls(self, throttle: float, brake: float):
        """
        throttle: 0–1, brake: 0–1
        """
        self._last_throttle = max(0.0, min(1.0, throttle))
        self._last_brake = max(0.0, min(1.0, brake))

    def step(self, dt_s: float):
        """
        Advance simulation by dt_s seconds.
        """
        if not self.engine_running or self.engine_health <= 0 or self.fuel_level_l <= 0:
            # Natural slowdown when engine off
            self._coast(dt_s)
            self._cool_engine(dt_s)
            return

        # Convert speed to m/s
        v_ms = self.speed_kmh / 3.6

        # Simple longitudinal dynamics
        # Engine force ~ power / v (limited), minus drag and rolling resistance
        # Avoid division by zero at standstill
        min_speed_ms = 0.1
        eff_speed = max(v_ms, min_speed_ms)

        engine_power_w = self._last_throttle * self.max_engine_power_kw * 1000.0
        engine_force_n = engine_power_w / eff_speed

        # Resistive forces (very simplified)
        c_drag = 0.3       # drag coefficient (lumped)
        rho_air = 1.2      # air density
        frontal_area = 2.2 # m^2
        drag_force_n = 0.5 * c_drag * rho_air * frontal_area * v_ms * v_ms

        c_roll = 12.0      # rolling resistance constant
        rolling_force_n = c_roll * self.mass_kg

        brake_force_n = self._last_brake * 8000.0

        net_force_n = engine_force_n - drag_force_n - rolling_force_n - brake_force_n
        accel_ms2 = net_force_n / self.mass_kg

        # Integrate speed and position
        v_ms_new = max(0.0, v_ms + accel_ms2 * dt_s)
        avg_v_ms = 0.5 * (v_ms + v_ms_new)
        self.speed_kmh = v_ms_new * 3.6
        self.position_km += avg_v_ms * dt_s / 1000.0

        # Fuel consumption (very simplified: proportional to throttle and power)
        fuel_burn_l_per_s = 0.00004 * self._last_throttle * (engine_power_w / 1000.0)
        self.fuel_level_l = max(0.0, self.fuel_level_l - fuel_burn_l_per_s * dt_s)

        # Engine temperature dynamics
        self._update_engine_temp(dt_s)
        # Engine health degradation
        self._update_engine_health(dt_s)

        # If fuel depleted or engine failed, stop engine
        if self.fuel_level_l <= 0 or self.engine_health <= 0:
            self.stop_engine()

    def _coast(self, dt_s: float):
        # Basic coasting drag
        v_ms = self.speed_kmh / 3.6
        drag = 0.2 * v_ms
        v_ms_new = max(0.0, v_ms - drag * dt_s / max(self.mass_kg, 1.0))
        avg_v_ms = 0.5 * (v_ms + v_ms_new)
        self.speed_kmh = v_ms_new * 3.6
        self.position_km += avg_v_ms * dt_s / 1000.0

    def _cool_engine(self, dt_s: float):
        # Cool toward idle_temp_c
        k_cool = 0.02
        self.engine_temp_c += -k_cool * (self.engine_temp_c - self.idle_temp_c) * dt_s

    def _update_engine_temp(self, dt_s: float):
        # Heat from throttle and speed
        heat_rate = 0.15 * self._last_throttle * (1.0 + self.speed_kmh / 100.0)
        # Cooling proportional to temperature difference
        cool_rate = 0.03 * max(0.0, self.engine_temp_c - self.idle_temp_c)
        dT = (heat_rate - cool_rate) * dt_s * 10.0
        self.engine_temp_c += dT

        # Clamp
        if self.engine_temp_c < self.idle_temp_c:
            self.engine_temp_c = self.idle_temp_c
        if self.engine_temp_c > self.max_temp_c + 20:
            self.engine_temp_c = self.max_temp_c + 20

    def _update_engine_health(self, dt_s: float):
        # If above max_temp, slowly damage engine
        if self.engine_temp_c > self.max_temp_c:
            over = self.engine_temp_c - self.max_temp_c
            damage_rate = 0.0001 * over  # higher temp -> faster damage
            self.engine_health = max(0.0, self.engine_health - damage_rate * dt_s)

    def get_status(self):
        return {
            "speed_kmh": self.speed_kmh,
            "position_km": self.position_km,
            "fuel_level_l": self.fuel_level_l,
            "fuel_percent": 100.0 * self.fuel_level_l / self.fuel_tank_l,
            "engine_temp_c": self.engine_temp_c,
            "engine_running": self.engine_running,
            "engine_health": self.engine_health,
            "throttle": self._last_throttle,
            "brake": self._last_brake,
        }
