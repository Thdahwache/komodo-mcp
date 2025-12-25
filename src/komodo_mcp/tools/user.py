"""MCP tools for Komodo user management operations."""

from komodo_mcp.tools._shared import ensure_dict_response, get_client


async def list_api_keys() -> dict:
    """List all API keys for the current user.

    Returns:
        List of API keys with their metadata
    """
    client = get_client()
    response = await client.user_list_api_keys()
    return ensure_dict_response(response, "api_keys")


async def create_api_key(name: str) -> dict:
    """Create a new API key for the current user.

    Args:
        name: Name/label for the API key

    Returns:
        Created API key information including the key and secret
    """
    client = get_client()
    response = await client.user_create_api_key(name)
    return ensure_dict_response(response, "api_key")


async def delete_api_key(key_id: str) -> dict:
    """Delete an API key.

    Args:
        key_id: ID of the API key to delete

    Returns:
        Deletion confirmation
    """
    client = get_client()
    response = await client.user_delete_api_key(key_id)
    return ensure_dict_response(response, "result")

