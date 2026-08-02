import logging
import time
import functools
from abc import ABC, abstractmethod

# Configure logging to write to app.log as well as optionally screen/console
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s - %(message)s',
    handlers=[
        logging.FileHandler("app.log", encoding="utf-8"),
    ]
)

class Middleware(ABC):
    """Abstract Base Class for middlewares demonstrating Abstraction."""
    @abstractmethod
    def __call__(self, func):
        pass

class LoggingMiddleware(Middleware):
    """OOP Logging Middleware demonstrating encapsulation and inheritance."""
    def __init__(self, logger_name: str = "MaverickBank"):
        self._logger = logging.getLogger(logger_name)

    def __call__(self, func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            self._logger.info(f"ENTER - Function: {func.__name__} | Args: {args} | Kwargs: {kwargs}")
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                duration = time.time() - start_time
                self._logger.info(f"EXIT - Function: {func.__name__} completed successfully | Duration: {duration:.4f}s")
                return result
            except Exception as e:
                duration = time.time() - start_time
                self._logger.error(
                    f"ERROR - Function: {func.__name__} failed | Duration: {duration:.4f}s | Exception: {type(e).__name__}: {str(e)}", 
                    exc_info=True
                )
                raise e
        return wrapper
