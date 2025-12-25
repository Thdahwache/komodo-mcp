"""MCP tools for Komodo read operations."""

from komodo_mcp.tools._shared import ensure_dict_response, get_client


async def get_deployment(deployment: str) -> dict:
    """Get detailed information about a specific deployment.

    Args:
        deployment: Deployment ID

    Returns:
        Deployment information including configuration and status
    """
    client = get_client()
    response = await client.read_get_deployment(deployment)
    return ensure_dict_response(response, "deployment")


async def list_deployments() -> dict:
    """List all deployments.

    Returns:
        List of all deployments with their basic information
    """
    client = get_client()
    response = await client.read_list_deployments()
    return ensure_dict_response(response, "deployments")


async def get_build(build: str) -> dict:
    """Get detailed information about a specific build.

    Args:
        build: Build ID

    Returns:
        Build information including configuration and status
    """
    client = get_client()
    response = await client.read_get_build(build)
    return ensure_dict_response(response, "build")


async def list_builds() -> dict:
    """List all builds.

    Returns:
        List of all builds with their basic information
    """
    client = get_client()
    response = await client.read_list_builds()
    return ensure_dict_response(response, "builds")


async def get_stack(stack: str) -> dict:
    """Get detailed information about a specific stack.

    Args:
        stack: Stack ID

    Returns:
        Stack information including configuration
    """
    client = get_client()
    response = await client.read_get_stack(stack)
    return ensure_dict_response(response, "stack")


async def list_stacks() -> dict:
    """List all stacks.

    Returns:
        List of all stacks with their basic information
    """
    client = get_client()
    response = await client.read_list_stacks()
    return ensure_dict_response(response, "stacks")


async def get_server(server: str) -> dict:
    """Get detailed information about a specific server.

    Args:
        server: Server ID

    Returns:
        Server information including configuration and status
    """
    client = get_client()
    response = await client.read_get_server(server)
    return ensure_dict_response(response, "server")


async def list_servers() -> dict:
    """List all servers.

    Returns:
        List of all servers with their basic information
    """
    client = get_client()
    response = await client.read_list_servers()
    return ensure_dict_response(response, "servers")

