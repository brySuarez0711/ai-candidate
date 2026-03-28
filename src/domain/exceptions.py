class DomainError(Exception):
    """Base exception for domain errors."""


class InvalidInputError(DomainError):
    """Raised when input data is invalid."""


class LLMConnectionError(DomainError):
    """Raised when the LLM service is unreachable."""


class InvalidLLMResponseError(DomainError):
    """Raised when the LLM returns an unparseable or invalid response."""
