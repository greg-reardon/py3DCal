from tactile_calibration import LoadCell
from tactile_calibration import tools
import serial
import time

class SerialLoadCell(LoadCell):
    """
    Serial communication with microcontroller that returns force readings.
    """

    def __init__(self, port, baudrate=115200):
        super().__init__()
        self.name = "Serial Load Cell"
        self.conversion_factor = 51994.0
        self.units = "N"
        self.port = port
        self.baudrate = baudrate
        self.serial = None

    def connect(self):
        self.serial = serial.Serial(self.port, self.baudrate, timeout=1)
        tools.info(f"Connected to SerialLoadCell on {self.port}")
        time.sleep(0.1)  # Give serial port time to settle
        self.serial.write(b"u\n")  # Power up HX711
        self.serial.flush()
        self.listen()

    def disconnect(self):
        if self.serial:
            self.serial.write(b"d\n")  # Power down HX711
            self.serial.flush()
            self.listen()
            time.sleep(0.05)  # Ensure command is processed before closing
            self.serial.close()
            self.serial = None
            tools.info("Disconnected from SerialLoadCell.")

    def read_scalar(self):
        return self.read_scalar_average(n=1)

    def read_scalar_average(self, n=5, max_timeout=2.0):
        """
        Send 'm n\n' to the microcontroller and return the averaged reading in Newtons.
        """
        if not self.serial:
            raise RuntimeError("SerialLoadCell not connected.")
        cmd = f"m {n}\n"
        self.serial.write(cmd.encode())
        self.serial.flush()
        raw = self.listen(timeout=max_timeout)
        if raw is None:
            tools.warning("SerialLoadCell timeout waiting for ending of serial transmission")
            return None
        return raw/self.conversion_factor
        #try:
        #    line = self.serial.readline().decode().strip()
        #    raw = float(line)
        #    return raw / self.conversion_factor  # Convert to Newtons
        #except:
        #    return None

    def tare(self):
        if not self.serial:
            raise RuntimeError("SerialLoadCell not connected.")
        self.serial.write(b"t\n")
        self.serial.flush()
        self.listen()


    def power_down(self):
        if self.serial:
            self.serial.write(b"p\n")
            self.serial.flush()
            self.listen()

    def power_up(self):
        if self.serial:
            self.serial.write(b"u\n")
            self.serial.flush()
            self.listen()

    def listen(self, timeout=2.0):
        """
        Listens for prefixed serial messages until an 'x' end marker is received signifying transmission end.
        - Handles:
            'v ' → value (expects integer)
            'd ' → debug/info
            'e ' → error
            'x' → end of transmission
        Returns:
            int value from first 'v ' line (or None if no 'v ' was sent).
        """
        value = None
        start_time = time.time()
        while time.time() - start_time < timeout:
            line = self.serial.readline().decode().strip()
            if not line:
                continue

            if line.startswith("v "):
                if value is None:
                    try:
                        value = int(line[2:])
                    except ValueError:
                        tools.error(f"Malformed value: {line}")
            elif line.startswith("d "):
                tools.debug(f"{line[2:]}")
            elif line.startswith("e "):
                tools.error(f"{line[2:]}")
            elif line == "x":
                return value  # Might be None if no value was sent
            else:
                tools.error(f"Unknown prefix: {line}")

        tools.warning("Timeout waiting for end marker 'x'")
        return value  # Might still return a value even if x wasn't seen