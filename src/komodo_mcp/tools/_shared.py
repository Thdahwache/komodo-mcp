"""Shared utilities for MCP tools."""

from typing import Any

from komodo_mcp.client import KomodoClient
from komodo_mcp.context import get_config

_client: KomodoClient | None = None


def get_client() -> KomodoClient:
    """Get shared Komodo client instance using server context configuration.

    Returns:
        KomodoClient instance shared across all tools
    """
    global _client
    config = get_config()
    if _client is None:
        _client = KomodoClient(config)
    return _client


def ensure_dict_response(response: Any, key: str = "items") -> dict[str, Any]:
    """Ensure response is a dictionary, wrapping lists if necessary.
    
    FastMCP requires tool return values to be dictionaries.
    Komodo API sometimes returns lists directly (e.g., ListServers returns []).
    
    Args:
        response: API response (could be dict or list)
        key: Key to use when wrapping a list
        
    Returns:
        Dictionary response (original if already dict, wrapped if list)
    """
    if isinstance(response, dict):
        return response
    if isinstance(response, list):
        return {key: response, "count": len(response)}
    # For any other type, wrap it
    return {"data": response}
