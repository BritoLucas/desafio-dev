class CnabParseError(Exception):
    """Raised when a CNAB line cannot be parsed."""


class InvalidTransactionTypeError(CnabParseError):
    """Raised when a transaction type code is not in 1-9."""


class AuthError(Exception):
    """Raised on OAuth or JWT errors."""
