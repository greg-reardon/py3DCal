from abc import ABC, abstractmethod
import time

class LoadCell(ABC):
    """
    Abstract base class for load cell interfaces (real or simulated).
    """

    def __init__(self):
        self.name = ""
        self.units = ""
        #self.default_calibration_file = "calibration_procs/e-skin/default.csv"

    @abstractmethod
    def connect(self):
        pass

    @abstractmethod
    def disconnect(self):
        pass

    @abstractmethod
    def read_scalar(self):
        """
        Returns:
            float: measured force in Newtons
        """
        pass

    @abstractmethod
    def read_scalar(self):
        """
        Returns:
            float: measured force in Newtons
        """
        pass

    def tare(self):
        """Optional: re-zero the sensor."""
        raise NotImplementedError("Tare not implemented for this LoadCell type.")

    def read_scalar_average(self, n=5, delay=0.02):
        """
        Take `n` scalar readings and return their average.

        Args:
            n (int): Number of samples to average.
            delay (float): Time to wait between readings (seconds).

        Returns:
            float: Averaged force value.
        """
        readings = []
        for _ in range(n):
            value = self.read_scalar()
            if value is not None:
                readings.append(value)
            time.sleep(delay)

        if not readings:
            return None

        return sum(readings) / len(readings)