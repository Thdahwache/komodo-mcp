"""MCP tools for Komodo authentication operations."""

from komodo_mcp.tools._shared import ensure_dict_response, get_client


async def login(username: str, password: str) -> dict:
    """Login to Komodo and obtain authentication token.

    Args:
        username: Username for authentication
        password: Password for authentication

    Returns:
        Authentication response containing token and user information
    """
    client = get_client()
    response = await client.auth_login(username, password)
    return ensure_dict_response(response, "auth")

