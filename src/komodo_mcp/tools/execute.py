"""MCP tools for Komodo execute operations."""

from typing import Any

from komodo_mcp.tools._shared import ensure_dict_response, get_client


async def run_build(build: str, options: dict[str, Any] | None = None) -> dict:
    """Execute/run a build.

    Args:
        build: Build ID to execute
        options: Optional execution options (e.g., environment variables, timeout)

    Returns:
        Build execution result and status
    """
    client = get_client()
    response = await client.execute_run_build(build, options)
    return ensure_dict_response(response, "result")


async def run_deployment(deployment: str, options: dict[str, Any] | None = None) -> dict:
    """Execute/run a deployment.

    Args:
        deployment: Deployment ID to execute
        options: Optional execution options (e.g., environment variables, timeout)

    Returns:
        Deployment execution result and status
    """
    client = get_client()
    response = await client.execute_run_deployment(deployment, options)
    return ensure_dict_response(response, "result")


async def stop_build(build: str) -> dict:
    """Stop a running build.

    Args:
        build: Build ID to stop

    Returns:
        Stop confirmation
    """
    client = get_client()
    response = await client.execute_stop_build(build)
    return ensure_dict_response(response, "result")


async def stop_deployment(deployment: str) -> dict:
    """Stop a running deployment.

    Args:
        deployment: Deployment ID to stop

    Returns:
        Stop confirmation
    """
    client = get_client()
    response = await client.execute_stop_deployment(deployment)
    return ensure_dict_response(response, "result")

