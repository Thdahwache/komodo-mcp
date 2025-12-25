"""FastMCP server for Komodo API."""

import logging
from typing import Any

from fastmcp import FastMCP
from fastmcp.server.middleware import Middleware

from komodo_mcp.config import KomodoConfig
from komodo_mcp.context import set_config
from komodo_mcp.errors import KomodoConfigError
from komodo_mcp.tools import auth, execute, read, terminal, user, write

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class KomodoInitMiddleware(Middleware):
    """Middleware to handle Komodo configuration during MCP initialization."""

    async def on_initialize(self, context, call_next):
        """Intercept initialize requests to extract Komodo configuration.

        Args:
            context: Middleware context containing the initialize request
            call_next: Next middleware in the chain

        Returns:
            Initialize result
        """
        # Extract initialization options from the request
        message = context.message
        logger.debug(f"Initialize message type: {type(message)}")
        logger.debug(f"Message params type: {type(message.params) if hasattr(message, 'params') else 'No params'}")

        # Try to access initializationOptions from message.params
        init_options = None
        if hasattr(message, 'params') and message.params:
            # Try as attribute (FastMCP 2.x pattern)
            init_options = getattr(message.params, 'initializationOptions', None)
            # Try as dict access if params is a dict-like object
            if init_options is None and hasattr(message.params, 'get'):
                init_options = message.params.get('initializationOptions')

        logger.info(f"Initialization options found: {init_options is not None}")
        if init_options:
            # Log safe information without exposing sensitive data
            has_address = 'komodo_address' in init_options or 'address' in init_options
            has_api_key = 'komodo_api_key' in init_options or 'api_key' in init_options
            has_api_secret = 'komodo_api_secret' in init_options or 'api_secret' in init_options
            logger.info(f"Initialization options received: address={has_address}, api_key={has_api_key}, api_secret={has_api_secret}")
            try:
                # Create config from initialization options
                config = KomodoConfig.from_env_or_dict(init_options)
                set_config(config)
                logger.info(
                    f"Server initialized with client config. Komodo address: {config.address}"
                )
            except KomodoConfigError as e:
                logger.warning(f"Failed to initialize with client config: {e}. Will fall back to environment variables.")
        else:
            logger.warning("No initialization options found in initialize request")

        # Continue with the normal initialization process
        return await call_next(context)


# Initialize FastMCP server
server = FastMCP("Komodo MCP Server")

# Add initialization middleware
server.add_middleware(KomodoInitMiddleware())




# Auth tools
@server.tool()
async def komodo_login(username: str, password: str) -> dict[str, Any]:
    """Login to Komodo and obtain authentication token.

    Args:
        username: Username for authentication
        password: Password for authentication

    Returns:
        Authentication response containing token and user information
    """
    try:
        return await auth.login(username, password)
    except Exception as e:
        logger.error(f"Error in komodo_login: {e}")
        raise


# User tools
@server.tool()
async def komodo_list_api_keys() -> dict[str, Any]:
    """List all API keys for the current user.

    Returns:
        List of API keys with their metadata
    """
    try:
        return await user.list_api_keys()
    except Exception as e:
        logger.error(f"Error in komodo_list_api_keys: {e}")
        raise


@server.tool()
async def komodo_create_api_key(name: str) -> dict[str, Any]:
    """Create a new API key for the current user.

    Args:
        name: Name/label for the API key

    Returns:
        Created API key information including the key and secret
    """
    try:
        return await user.create_api_key(name)
    except Exception as e:
        logger.error(f"Error in komodo_create_api_key: {e}")
        raise


@server.tool()
async def komodo_delete_api_key(key_id: str) -> dict[str, Any]:
    """Delete an API key.

    Args:
        key_id: ID of the API key to delete

    Returns:
        Deletion confirmation
    """
    try:
        return await user.delete_api_key(key_id)
    except Exception as e:
        logger.error(f"Error in komodo_delete_api_key: {e}")
        raise


# Read tools
@server.tool()
async def komodo_get_deployment(deployment: str) -> dict[str, Any]:
    """Get detailed information about a specific deployment.

    Args:
        deployment: Deployment ID

    Returns:
        Deployment information including configuration and status
    """
    try:
        return await read.get_deployment(deployment)
    except Exception as e:
        logger.error(f"Error in komodo_get_deployment: {e}")
        raise


@server.tool()
async def komodo_list_deployments() -> dict[str, Any]:
    """List all deployments.

    Returns:
        List of all deployments with their basic information
    """
    try:
        return await read.list_deployments()
    except Exception as e:
        logger.error(f"Error in komodo_list_deployments: {e}")
        raise


@server.tool()
async def komodo_get_build(build: str) -> dict[str, Any]:
    """Get detailed information about a specific build.

    Args:
        build: Build ID

    Returns:
        Build information including configuration and status
    """
    try:
        return await read.get_build(build)
    except Exception as e:
        logger.error(f"Error in komodo_get_build: {e}")
        raise


@server.tool()
async def komodo_list_builds() -> dict[str, Any]:
    """List all builds.

    Returns:
        List of all builds with their basic information
    """
    try:
        return await read.list_builds()
    except Exception as e:
        logger.error(f"Error in komodo_list_builds: {e}")
        raise


@server.tool()
async def komodo_get_stack(stack: str) -> dict[str, Any]:
    """Get detailed information about a specific stack.

    Args:
        stack: Stack ID

    Returns:
        Stack information including configuration
    """
    try:
        return await read.get_stack(stack)
    except Exception as e:
        logger.error(f"Error in komodo_get_stack: {e}")
        raise


@server.tool()
async def komodo_list_stacks() -> dict[str, Any]:
    """List all stacks.

    Returns:
        List of all stacks with their basic information
    """
    try:
        return await read.list_stacks()
    except Exception as e:
        logger.error(f"Error in komodo_list_stacks: {e}")
        raise


@server.tool()
async def komodo_get_server(server: str) -> dict[str, Any]:
    """Get detailed information about a specific server.

    Args:
        server: Server ID

    Returns:
        Server information including configuration and status
    """
    try:
        return await read.get_server(server)
    except Exception as e:
        logger.error(f"Error in komodo_get_server: {e}")
        raise


@server.tool()
async def komodo_list_servers() -> dict[str, Any]:
    """List all servers.

    Returns:
        List of all servers with their basic information
    """
    try:
        return await read.list_servers()
    except Exception as e:
        logger.error(f"Error in komodo_list_servers: {e}")
        raise


# Write tools
@server.tool()
async def komodo_create_deployment(config: dict[str, Any]) -> dict[str, Any]:
    """Create a new deployment.

    Args:
        config: Deployment configuration dictionary

    Returns:
        Created deployment information
    """
    try:
        return await write.create_deployment(config)
    except Exception as e:
        logger.error(f"Error in komodo_create_deployment: {e}")
        raise


@server.tool()
async def komodo_update_deployment(id: str, config: dict[str, Any]) -> dict[str, Any]:
    """Update an existing deployment.

    Args:
        id: Deployment ID
        config: Updated deployment configuration dictionary

    Returns:
        Updated deployment information
    """
    try:
        return await write.update_deployment(id, config)
    except Exception as e:
        logger.error(f"Error in komodo_update_deployment: {e}")
        raise


@server.tool()
async def komodo_delete_deployment(id: str) -> dict[str, Any]:
    """Delete a deployment.

    Args:
        id: Deployment ID

    Returns:
        Deletion confirmation
    """
    try:
        return await write.delete_deployment(id)
    except Exception as e:
        logger.error(f"Error in komodo_delete_deployment: {e}")
        raise


@server.tool()
async def komodo_create_build(config: dict[str, Any]) -> dict[str, Any]:
    """Create a new build.

    Args:
        config: Build configuration dictionary

    Returns:
        Created build information
    """
    try:
        return await write.create_build(config)
    except Exception as e:
        logger.error(f"Error in komodo_create_build: {e}")
        raise


@server.tool()
async def komodo_update_build(id: str, config: dict[str, Any]) -> dict[str, Any]:
    """Update an existing build.

    Args:
        id: Build ID
        config: Updated build configuration dictionary

    Returns:
        Updated build information
    """
    try:
        return await write.update_build(id, config)
    except Exception as e:
        logger.error(f"Error in komodo_update_build: {e}")
        raise


@server.tool()
async def komodo_delete_build(id: str) -> dict[str, Any]:
    """Delete a build.

    Args:
        id: Build ID

    Returns:
        Deletion confirmation
    """
    try:
        return await write.delete_build(id)
    except Exception as e:
        logger.error(f"Error in komodo_delete_build: {e}")
        raise


@server.tool()
async def komodo_create_stack(config: dict[str, Any]) -> dict[str, Any]:
    """Create a new stack.

    Args:
        config: Stack configuration dictionary

    Returns:
        Created stack information
    """
    try:
        return await write.create_stack(config)
    except Exception as e:
        logger.error(f"Error in komodo_create_stack: {e}")
        raise


@server.tool()
async def komodo_update_stack(id: str, config: dict[str, Any]) -> dict[str, Any]:
    """Update an existing stack.

    Args:
        id: Stack ID
        config: Updated stack configuration dictionary

    Returns:
        Updated stack information
    """
    try:
        return await write.update_stack(id, config)
    except Exception as e:
        logger.error(f"Error in komodo_update_stack: {e}")
        raise


@server.tool()
async def komodo_delete_stack(id: str) -> dict[str, Any]:
    """Delete a stack.

    Args:
        id: Stack ID

    Returns:
        Deletion confirmation
    """
    try:
        return await write.delete_stack(id)
    except Exception as e:
        logger.error(f"Error in komodo_delete_stack: {e}")
        raise


@server.tool()
async def komodo_create_server(config: dict[str, Any]) -> dict[str, Any]:
    """Create a new server.

    Args:
        config: Server configuration dictionary

    Returns:
        Created server information
    """
    try:
        return await write.create_server(config)
    except Exception as e:
        logger.error(f"Error in komodo_create_server: {e}")
        raise


@server.tool()
async def komodo_update_server(id: str, config: dict[str, Any]) -> dict[str, Any]:
    """Update an existing server.

    Args:
        id: Server ID
        config: Updated server configuration dictionary

    Returns:
        Updated server information
    """
    try:
        return await write.update_server(id, config)
    except Exception as e:
        logger.error(f"Error in komodo_update_server: {e}")
        raise


@server.tool()
async def komodo_delete_server(id: str) -> dict[str, Any]:
    """Delete a server.

    Args:
        id: Server ID

    Returns:
        Deletion confirmation
    """
    try:
        return await write.delete_server(id)
    except Exception as e:
        logger.error(f"Error in komodo_delete_server: {e}")
        raise


# Execute tools
@server.tool()
async def komodo_run_build(build: str, options: dict[str, Any] | None = None) -> dict[str, Any]:
    """Execute/run a build.

    Args:
        build: Build ID to execute
        options: Optional execution options (e.g., environment variables, timeout)

    Returns:
        Build execution result and status
    """
    try:
        return await execute.run_build(build, options)
    except Exception as e:
        logger.error(f"Error in komodo_run_build: {e}")
        raise


@server.tool()
async def komodo_run_deployment(deployment: str, options: dict[str, Any] | None = None) -> dict[str, Any]:
    """Execute/run a deployment.

    Args:
        deployment: Deployment ID to execute
        options: Optional execution options (e.g., environment variables, timeout)

    Returns:
        Deployment execution result and status
    """
    try:
        return await execute.run_deployment(deployment, options)
    except Exception as e:
        logger.error(f"Error in komodo_run_deployment: {e}")
        raise


@server.tool()
async def komodo_stop_build(build: str) -> dict[str, Any]:
    """Stop a running build.

    Args:
        build: Build ID to stop

    Returns:
        Stop confirmation
    """
    try:
        return await execute.stop_build(build)
    except Exception as e:
        logger.error(f"Error in komodo_stop_build: {e}")
        raise


@server.tool()
async def komodo_stop_deployment(deployment: str) -> dict[str, Any]:
    """Stop a running deployment.

    Args:
        deployment: Deployment ID to stop

    Returns:
        Stop confirmation
    """
    try:
        return await execute.stop_deployment(deployment)
    except Exception as e:
        logger.error(f"Error in komodo_stop_deployment: {e}")
        raise


# Terminal tools
@server.tool()
async def komodo_execute_command(server: str, command: str, options: dict[str, Any] | None = None) -> dict[str, Any]:
    """Execute a command on a server via terminal.

    Args:
        server: Server ID where the command should be executed
        command: Command to execute (e.g., 'ls -la', 'docker ps')
        options: Optional execution options (e.g., working directory, timeout, environment variables)

    Returns:
        Command execution result including stdout, stderr, and exit code
    """
    try:
        return await terminal.execute_command(server, command, options)
    except Exception as e:
        logger.error(f"Error in komodo_execute_command: {e}")
        raise

