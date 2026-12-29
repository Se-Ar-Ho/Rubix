"""Rubix exceptions."""


class RubixError(Exception):
    """Base exception."""


class NetworkError(RubixError):
    """Network error."""


class APIError(RubixError):
    """API error."""

    def __init__(self, message, response=None):
        super().__init__(message)
        self.response = response
