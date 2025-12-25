"""MCP tools for Komodo terminal operations."""

from typing import Any

from komodo_mcp.tools._shared import ensure_dict_response, get_client


async def execute_command(server: str, command: str, options: dict[str, Any] | None = None) -> dict:
    """Execute a command on a server via terminal.

    Args:
        server: Server ID where the command should be executed
        command: Command to execute (e.g., 'ls -la', 'docker ps')
        options: Optional execution options (e.g., working directory, timeout, environment variables)

    Returns:
        Command execution result including stdout, stderr, and exit code
    """
    client = get_client()
    response = await client.terminal_execute_command(server, command, options)
    return ensure_dict_response(response, "result")

