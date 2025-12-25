"""MCP tools for Komodo write operations."""

from typing import Any

from komodo_mcp.tools._shared import ensure_dict_response, get_client


async def create_deployment(config: dict[str, Any]) -> dict:
    """Create a new deployment.

    Args:
        config: Deployment configuration dictionary

    Returns:
        Created deployment information
    """
    client = get_client()
    response = await client.write_create_deployment(config)
    return ensure_dict_response(response, "deployment")


async def update_deployment(id: str, config: dict[str, Any]) -> dict:
    """Update an existing deployment.

    Args:
        id: Deployment ID
        config: Updated deployment configuration dictionary

    Returns:
        Updated deployment information
    """
    client = get_client()
    response = await client.write_update_deployment(id, config)
    return ensure_dict_response(response, "deployment")


async def delete_deployment(id: str) -> dict:
    """Delete a deployment.

    Args:
        id: Deployment ID

    Returns:
        Deletion confirmation
    """
    client = get_client()
    response = await client.write_delete_deployment(id)
    return ensure_dict_response(response, "result")


async def create_build(config: dict[str, Any]) -> dict:
    """Create a new build.

    Args:
        config: Build configuration dictionary

    Returns:
        Created build information
    """
    client = get_client()
    response = await client.write_create_build(config)
    return ensure_dict_response(response, "build")


async def update_build(id: str, config: dict[str, Any]) -> dict:
    """Update an existing build.

    Args:
        id: Build ID
        config: Updated build configuration dictionary

    Returns:
        Updated build information
    """
    client = get_client()
    response = await client.write_update_build(id, config)
    return ensure_dict_response(response, "build")


async def delete_build(id: str) -> dict:
    """Delete a build.

    Args:
        id: Build ID

    Returns:
        Deletion confirmation
    """
    client = get_client()
    response = await client.write_delete_build(id)
    return ensure_dict_response(response, "result")


async def create_stack(config: dict[str, Any]) -> dict:
    """Create a new stack.

    Args:
        config: Stack configuration dictionary

    Returns:
        Created stack information
    """
    client = get_client()
    response = await client.write_create_stack(config)
    return ensure_dict_response(response, "stack")


async def update_stack(id: str, config: dict[str, Any]) -> dict:
    """Update an existing stack.

    Args:
        id: Stack ID
        config: Updated stack configuration dictionary

    Returns:
        Updated stack information
    """
    client = get_client()
    response = await client.write_update_stack(id, config)
    return ensure_dict_response(response, "stack")


async def delete_stack(id: str) -> dict:
    """Delete a stack.

    Args:
        id: Stack ID

    Returns:
        Deletion confirmation
    """
    client = get_client()
    response = await client.write_delete_stack(id)
    return ensure_dict_response(response, "result")


async def create_server(config: dict[str, Any]) -> dict:
    """Create a new server.

    Args:
        config: Server configuration dictionary

    Returns:
        Created server information
    """
    client = get_client()
    response = await client.write_create_server(config)
    return ensure_dict_response(response, "server")


async def update_server(id: str, config: dict[str, Any]) -> dict:
    """Update an existing server.

    Args:
        id: Server ID
        config: Updated server configuration dictionary

    Returns:
        Updated server information
    """
    client = get_client()
    response = await client.write_update_server(id, config)
    return ensure_dict_response(response, "server")


async def delete_server(id: str) -> dict:
    """Delete a server.

    Args:
        id: Server ID

    Returns:
        Deletion confirmation
    """
    client = get_client()
    response = await client.write_delete_server(id)
    return ensure_dict_response(response, "result")

