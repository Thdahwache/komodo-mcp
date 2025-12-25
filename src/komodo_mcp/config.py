"""Configuration management for Komodo MCP server."""

import os
import re
from typing import Any, Self
from urllib.parse import urlparse

from dotenv import load_dotenv

from komodo_mcp.errors import KomodoConfigError

# Load environment variables from .env file if it exists
load_dotenv()


class KomodoConfig:
    """Configuration for Komodo API connection."""

    def __init__(
        self,
        address: str,
        api_key: str,
        api_secret: str,
        timeout: float = 30.0,
        long_timeout: float = 300.0,
    ):
        """Initialize Komodo configuration.

        Args:
            address: Base URL of Komodo instance (e.g., https://komodo.example.com)
            api_key: Komodo API key
            api_secret: Komodo API secret
            timeout: Default timeout for API requests in seconds (default: 30.0)
            long_timeout: Timeout for long-running operations like builds/deployments in seconds (default: 300.0)

        Raises:
            KomodoConfigError: If any required parameter is missing or invalid
        """
        if not address:
            raise KomodoConfigError("KOMODO_ADDRESS is required")
        if not api_key:
            raise KomodoConfigError("KOMODO_API_KEY is required")
        if not api_secret:
            raise KomodoConfigError("KOMODO_API_SECRET is required")

        # Validate inputs
        self._validate_address(address)
        self._validate_api_key(api_key, "api_key")
        self._validate_api_key(api_secret, "api_secret")

        # Ensure address doesn't end with a slash
        self.address = address.rstrip("/")
        self.api_key = api_key
        self.api_secret = api_secret
        self.timeout = timeout
        self.long_timeout = long_timeout

    def _validate_address(self, address: str) -> None:
        """Validate URL format and scheme for address.

        Args:
            address: URL string to validate

        Raises:
            KomodoConfigError: If URL format is invalid
        """
        parsed = urlparse(address)
        if not parsed.scheme or parsed.scheme not in ('http', 'https'):
            raise KomodoConfigError("Invalid URL scheme - must be http or https")
        if not parsed.netloc:
            raise KomodoConfigError("Invalid URL format for address")

    def _validate_api_key(self, key: str, field_name: str) -> None:
        """Validate API key format.

        Args:
            key: API key string to validate
            field_name: Field name for error reporting

        Raises:
            KomodoConfigError: If API key format is invalid
        """
        if not re.match(r'^[a-zA-Z0-9\-_\.]+$', key):
            raise KomodoConfigError(f"Invalid format for {field_name} - only alphanumeric, hyphens, underscores, and dots allowed")

    @classmethod
    def from_dict(cls, params: dict[str, Any]) -> Self:
        """Create configuration from dictionary (client-provided parameters).

        Args:
            params: Dictionary containing configuration parameters.
                   Expected keys: 'komodo_address' or 'address',
                                 'komodo_api_key' or 'api_key',
                                 'komodo_api_secret' or 'api_secret'

        Returns:
            KomodoConfig instance

        Raises:
            KomodoConfigError: If required parameters are missing or invalid
        """
        # Support both snake_case with prefix and without
        address = params.get("komodo_address") or params.get("address")
        api_key = params.get("komodo_api_key") or params.get("api_key")
        api_secret = params.get("komodo_api_secret") or params.get("api_secret")

        if not address:
            raise KomodoConfigError(
                "komodo_address or address parameter is required in initialization options"
            )
        if not api_key:
            raise KomodoConfigError(
                "komodo_api_key or api_key parameter is required in initialization options"
            )
        if not api_secret:
            raise KomodoConfigError(
                "komodo_api_secret or api_secret parameter is required in initialization options"
            )

        return cls(address=address, api_key=api_key, api_secret=api_secret)

    @classmethod
    def from_env(cls) -> Self:
        """Create configuration from environment variables.

        Returns:
            KomodoConfig instance

        Raises:
            KomodoConfigError: If required environment variables are missing
        """
        address = os.getenv("KOMODO_ADDRESS")
        api_key = os.getenv("KOMODO_API_KEY")
        api_secret = os.getenv("KOMODO_API_SECRET")

        if not address:
            raise KomodoConfigError(
                "KOMODO_ADDRESS environment variable is not set. "
                "Please set it to your Komodo instance URL (e.g., https://komodo.example.com)"
            )
        if not api_key:
            raise KomodoConfigError(
                "KOMODO_API_KEY environment variable is not set. "
                "Please set it to your Komodo API key"
            )
        if not api_secret:
            raise KomodoConfigError(
                "KOMODO_API_SECRET environment variable is not set. "
                "Please set it to your Komodo API secret"
            )

        return cls(address=address, api_key=api_key, api_secret=api_secret)

    @classmethod
    def from_env_or_dict(cls, params: dict[str, Any] | None = None) -> Self:
        """Create configuration from client params or environment variables.

        Priority: client params > environment variables

        Args:
            params: Optional dictionary containing client-provided configuration

        Returns:
            KomodoConfig instance

        Raises:
            KomodoConfigError: If neither client params nor env vars provide required config
        """
        # Try client-provided parameters first
        if params:
            try:
                return cls.from_dict(params)
            except KomodoConfigError:
                # If client params incomplete, fall back to env vars
                pass

        # Fall back to environment variables
        try:
            return cls.from_env()
        except KomodoConfigError as e:
            raise KomodoConfigError(
                f"Configuration not provided. Either provide initialization options "
                f"(komodo_address, komodo_api_key, komodo_api_secret) or set environment variables. "
                f"Original error: {e}"
            ) from e
