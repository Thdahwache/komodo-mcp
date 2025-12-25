"""Custom exception classes for Komodo MCP server."""


class KomodoMCPError(Exception):
    """Base exception for Komodo MCP errors."""

    pass


class KomodoAPIError(KomodoMCPError):
    """Exception raised when Komodo API returns an error."""

    def __init__(self, message: str, trace: list[str] | None = None, status_code: int | None = None):
        """Initialize Komodo API error.

        Args:
            message: Error message from Komodo API
            trace: Optional traceback from Komodo API
            status_code: Optional HTTP status code
        """
        super().__init__(message)
        self.message = message
        self.trace = trace or []
        self.status_code = status_code

    def __str__(self) -> str:
        """Return formatted error message."""
        if self.trace:
            trace_str = "\n".join(f"  {line}" for line in self.trace)
            return f"{self.message}\nTrace:\n{trace_str}"
        return self.message


class KomodoConfigError(KomodoMCPError):
    """Exception raised when configuration is invalid or missing."""

    pass


class KomodoConnectionError(KomodoMCPError):
    """Exception raised when connection to Komodo API fails."""

    pass

