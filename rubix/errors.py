"""Rubix exceptions."""


class RubixError(Exception):
    """Base exception for all Rubix errors."""


class NetworkError(RubixError):
    """Raised when a network request fails."""


class APIError(RubixError):
    """Raised when Rubika API returns an error."""

    def __init__(
        self,
        message,
        response=None,
        status=None
    ):
        super().__init__(message)

        self.response = response
        self.status = status
