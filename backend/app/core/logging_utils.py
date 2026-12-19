import logging
import re
from typing import Iterable


class SecretRedactingFilter(logging.Filter):
    """Ensure API secrets, Bearer tokens, and JWT keys are never written to logs."""

    TOKEN_PATTERN = re.compile(
        r"(Bearer\s+[A-Za-z0-9\-._~+/]+=*|AIza[0-9A-Za-z\-_]+|gsk_[A-Za-z0-9]+|hsk_[A-Za-z0-9]+|([?&](?:api_key|key|token)=)[^&\s]+)"
    )

    def __init__(self, secrets: Iterable[str] = ()):
        super().__init__()
        self._secrets = [s for s in secrets if s and len(s) >= 6]

    def _scrub(self, text: str) -> str:
        cleaned = self.TOKEN_PATTERN.sub(
            lambda m: f"{m.group(2)}[REDACTED_SECRET]" if m.group(2) else "[REDACTED_SECRET]",
            text,
        )
        for secret in self._secrets:
            if secret in cleaned:
                cleaned = cleaned.replace(secret, "[REDACTED_SECRET]")
        return cleaned

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = self._scrub(record.msg)
        if record.args:
            if isinstance(record.args, tuple):
                record.args = tuple(
                    self._scrub(a) if isinstance(a, str) else a for a in record.args
                )
            elif isinstance(record.args, dict):
                record.args = {
                    k: (self._scrub(v) if isinstance(v, str) else v)
                    for k, v in record.args.items()
                }
        return True


def configure_logging(secrets: Iterable[str] = ()) -> logging.Logger:
    logger = logging.getLogger("creatoros")
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    redactor = SecretRedactingFilter(secrets)
    for handler in logger.handlers:
        if not any(isinstance(f, SecretRedactingFilter) for f in handler.filters):
            handler.addFilter(redactor)
    return logger
