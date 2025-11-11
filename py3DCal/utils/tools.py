import serial
import sys
import glob

try:
    import colorama
    colorama.init()
    HAS_COLOR = True
except ImportError:
    HAS_COLOR = sys.stdout.isatty()

def list_com_ports():
        """ Prints serial port names

        :raises EnvironmentError:
            On unsupported or unknown platforms
        """
        if sys.platform.startswith('win'):
            ports = ['COM%s' % (i + 1) for i in range(256)]
        elif sys.platform.startswith('linux') or sys.platform.startswith('cygwin'):
            # this excludes your current terminal "/dev/tty"
            ports = glob.glob('/dev/tty[A-Za-z]*')
        elif sys.platform.startswith('darwin'):
            ports = glob.glob('/dev/tty.*')
        else:
            raise EnvironmentError('Unsupported platform')

        result = []
        for port in ports:
            try:
                s = serial.Serial(port)
                s.close()
                result.append(port)
            except (OSError, serial.SerialException):
                pass
        
        print('Available COM Ports: ', end='')
        print(result)
        print('\n')

def is_jupyter_notebook():
    try:
        get_ipython()
        return True
    except NameError:
        return False

def log(message, level="INFO"):
    colors = {
        "INFO": "\033[92m",     # Green
        "DEBUG": "\033[94m",    # Blue
        "WARNING": "\033[93m",  # Yellow
        "ERROR": "\033[91m",    # Red
    }
    color = colors.get(level.upper(), "") if HAS_COLOR else ""
    reset = "\033[0m" if HAS_COLOR else ""

    prefix = f"[{level.upper()}]"
    print(f"{color}{prefix}{reset} {message}")

def info(msg): log(msg, "INFO")
def debug(msg): log(msg, "DEBUG")
def warning(msg): log(msg, "WARNING")
def error(msg): log(msg, "ERROR")