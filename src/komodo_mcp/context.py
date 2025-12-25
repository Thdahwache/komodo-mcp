"""Server context for storing configuration state."""

import threading
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from komodo_mcp.config import KomodoConfig

# Global context to store configuration
_lock = threading.Lock()
_server_config: "KomodoConfig | None" = None


def get_config() -> "KomodoConfig":
    """Get the current Komodo configuration from server context.

    Returns:
        KomodoConfig instance

    Raises:
        KomodoConfigError: If configuration has not been initialized
    """
    from komodo_mcp.config import KomodoConfig
    from komodo_mcp.errors import KomodoConfigError

    with _lock:
        global _server_config
        if _server_config is None:
            # Try to load from environment as fallback
            try:
                _server_config = KomodoConfig.from_env()
                import logging

                logger = logging.getLogger(__name__)
                logger.info("Loaded configuration from environment variables")
            except KomodoConfigError as e:
                raise KomodoConfigError(
                    "Server not initialized. Please provide initialization options "
                    "(komodo_address, komodo_api_key, komodo_api_secret) or set environment variables."
                ) from e
        return _server_config


def set_config(config: "KomodoConfig") -> None:
    """Set the server configuration.

    Args:
        config: KomodoConfig instance to store
    """
    with _lock:
        global _server_config
        _server_config = config


def clear_config() -> None:
    """Clear the server configuration (useful for testing)."""
    with _lock:
        global _server_config
        _server_config = None

