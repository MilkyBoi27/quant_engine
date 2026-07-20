class QuantEngineError(Exception):
    """Base exception."""


class CollectorError(
    QuantEngineError
):
    pass


class ValidationError(
    QuantEngineError
):
    pass


class StorageError(
    QuantEngineError
):
    pass