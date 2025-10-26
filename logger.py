# CR: as mentioned before - bad name!
class Logger:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        self.RED = "\033[91m"
        self.GREEN = "\033[92m"
        self.YELLOW = "\033[93m"
        self.RESET = "\033[0m"
        self.MAGENTA = "\033[95m"

    def log(self, message: str, color: str):
        print(f"{color}{message}{self.RESET}")

    def log_failure(self, message: str):
        self.log(message, self.RED)

    def log_success(self, message: str):
        self.log(message, self.GREEN)

    def log_warning(self, message: str):
        self.log(message, self.YELLOW)

    def log_info(self, message: str):
        self.log(message, self.RESET)

    def log_magenta(self, message: str):
        self.log(message, self.MAGENTA)
