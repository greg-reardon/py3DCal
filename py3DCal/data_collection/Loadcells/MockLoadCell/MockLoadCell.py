from ..Sensor import Sensor
import time
import random

class MockLoadCell(LoadCell):
    """
    Simulates a load cell for testing without hardware.
    """

    def __init__(self, noise_std=0.05, base_force=1.0):
        super().__init__()
        self.name = "Mock Load Cell"
        self.units = "N"
        self.base_force = base_force
        self.noise_std = noise_std
        self.connected = False

    def connect(self):
        self.connected = True

    def disconnect(self):
        self.connected = False

    def read_scalar(self, base_force_override=None):
        """
        Simulate reading a force value.

        Args:
            base_force_override (float, optional): If provided, use this base force instead of the object's default.

        Returns:
            float: Simulated force reading.
        """
        if not self.connected:
            raise RuntimeError("Mock load cell not connected.")
        time.sleep(0.05)
        base_force = self.base_force if base_force_override is None else base_force_override
        return random.gauss(0,self.noise_std) + base_force

    def tare(self):
        print("[MOCK] Tare called (no actual action).")