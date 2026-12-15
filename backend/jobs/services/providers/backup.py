import logging
import time

from .base import AIBusy, AITimeout, Provider

logger = logging.getLogger(__name__)


class ProviderWithBackup(Provider):
    """Tries the main model, and the backup model once if the main one is busy or slow.

    Both tries share one time limit. The main model gets the first half of it, and the
    backup gets everything that is left.
    """

    def __init__(self, main, backup, timeout):
        self.main = main
        self.backup = backup
        self.timeout = timeout  # in seconds, for both tries together

    def generate_json(self, *args, **kwargs):
        started = time.monotonic()
        self.main.timeout = self.timeout / 2
        try:
            return self.main.generate_json(*args, **kwargs)
        except (AIBusy, AITimeout) as error:
            logger.warning(
                "%s failed with %s, trying %s",
                self.main.model,
                type(error).__name__,
                self.backup.model,
            )
        self.backup.timeout = self.timeout - (time.monotonic() - started)
        return self.backup.generate_json(*args, **kwargs)
