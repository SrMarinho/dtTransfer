"""Context manager that mutes the root DataReplicator logger.

Used during shadow / integration runs so that errors raised by shared code
(e.g. `Entity.connection()`, `FullQuery.run()`) do not leak into:
- `logs/YYYY/MM/YYYYMMDD.log` (scanned by `check_errors.py`)
- live Telegram via `TelegramHandler`

Example:
    with LoggerSilencer():
        process.run()  # any logger.error() inside is dropped
"""

import logging


class LoggerSilencer:
    """Silences both new (`DataReplicator`) and legacy (`dtTransfer`) loggers
    so neither writes to `logs/YYYY/MM/YYYYMMDD.log` during shadow runs.
    """

    def __init__(self, logger_names: tuple = ("DataReplicator", "dtTransfer")):
        self.logger_names = logger_names
        self._snapshots: list = []

    def __enter__(self):
        self._snapshots = []
        for name in self.logger_names:
            log = logging.getLogger(name)
            self._snapshots.append((log, log.level, list(log.handlers), log.disabled))
            log.handlers = []
            log.setLevel(logging.CRITICAL + 1)
            log.disabled = True
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        for log, level, handlers, disabled in self._snapshots:
            log.setLevel(level)
            log.handlers = handlers
            log.disabled = disabled
        self._snapshots = []
        return False
