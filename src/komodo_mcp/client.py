"""Python HTTP client for Komodo API."""

import json
from typing import Any

import httpx

from komodo_mcp.config import KomodoConfig
from komodo_mcp.errors import KomodoAPIError, KomodoConnectionError


class KomodoClient:
    """HTTP client for interacting with Komodo API."""

    def __init__(self, config: KomodoConfig):
        """Initialize Komodo client.

        Args:
            config: Komodo configuration
        """
        self.config = config
        self.base_url = config.address.rstrip("/")
        self.headers = {
            "Content-Type": "application/json",
            "X-Api-Key": config.api_key,
            "X-Api-Secret": config.api_secret,
        }
        self._client: httpx.AsyncClient | None = None
        self._long_client: httpx.AsyncClient | None = None

    async def _get_client(self, timeout: float | None = None) -> httpx.AsyncClient:
        """Get or create persistent HTTP client with connection pooling.

        Args:
            timeout: Optional timeout override, uses config.timeout if None

        Returns:
            AsyncClient instance with connection pooling configured
        """
        timeout_value = timeout or self.config.timeout
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                timeout=timeout_value,
                headers=self.headers,
                limits=httpx.Limits(max_keepalive_connections=20, max_connections=100)
            )
        # Update timeout if it changed
        elif timeout_value != self._client.timeout.read:
            await self._client.aclose()
            self._client = httpx.AsyncClient(
                timeout=timeout_value,
                headers=self.headers,
                limits=httpx.Limits(max_keepalive_connections=20, max_connections=100)
            )
        return self._client

    async def _get_long_client(self) -> httpx.AsyncClient:
        """Get or create persistent HTTP client with long timeout for builds/deployments.

        Returns:
            AsyncClient instance with long timeout for operations like builds/deployments
        """
        if self._long_client is None or self._long_client.is_closed:
            self._long_client = httpx.AsyncClient(
                timeout=self.config.long_timeout,
                headers=self.headers,
                limits=httpx.Limits(max_keepalive_connections=5, max_connections=20)  # Fewer connections for long ops
            )
        return self._long_client

    async def close(self) -> None:
        """Close the persistent HTTP clients."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
        if self._long_client and not self._long_client.is_closed:
            await self._long_client.aclose()

    async def _request(
        self,
        path: str,
        request_type: str,
        params: dict[str, Any] | None = None,
        use_long_timeout: bool = False,
    ) -> dict[str, Any]:
        """Make a request to Komodo API.

        Args:
            path: API path (e.g., '/read', '/write', '/execute')
            request_type: Request type (e.g., 'GetDeployment', 'UpdateBuild')
            params: Request parameters
            use_long_timeout: Whether to use long timeout for operations like builds/deployments

        Returns:
            API response as dictionary

        Raises:
            KomodoAPIError: If API returns an error
            KomodoConnectionError: If connection fails
        """
        url = f"{self.base_url}{path}"
        payload = {
            "type": request_type,
            "params": params or {},
        }

        try:
            if use_long_timeout:
                client = await self._get_long_client()
            else:
                client = await self._get_client()
            response = await client.post(url, json=payload)
            response.raise_for_status()

            data = response.json()

            # Check for Komodo API error format
            if "error" in data:
                trace = data.get("trace", [])
                raise KomodoAPIError(
                    message=data["error"],
                    trace=trace if isinstance(trace, list) else [],
                    status_code=response.status_code,
                )

            return data

        except httpx.HTTPStatusError as e:
            # Try to parse error response
            try:
                error_data = e.response.json()
                if "error" in error_data:
                    trace = error_data.get("trace", [])
                    raise KomodoAPIError(
                        message=error_data["error"],
                        trace=trace if isinstance(trace, list) else [],
                        status_code=e.response.status_code,
                    )
            except (json.JSONDecodeError, KeyError):
                pass

            raise KomodoAPIError(
                message=f"HTTP {e.response.status_code}: {e.response.text}",
                status_code=e.response.status_code,
            )

        except httpx.RequestError as e:
            raise KomodoConnectionError(f"Failed to connect to Komodo API: {e}") from e

    # Auth module methods
    async def auth_login(self, username: str, password: str) -> dict[str, Any]:
        """Login and obtain authentication token.

        Args:
            username: Username
            password: Password

        Returns:
            Authentication response with token
        """
        return await self._request("/auth", "Login", {"username": username, "password": password})

    # User module methods
    async def user_list_api_keys(self) -> dict[str, Any]:
        """List API keys for the current user.

        Returns:
            List of API keys
        """
        # ListApiKeys is in the /read module, not /user
        return await self._request("/read", "ListApiKeys")

    async def user_create_api_key(self, name: str) -> dict[str, Any]:
        """Create a new API key.

        Args:
            name: Name for the API key

        Returns:
            Created API key information
        """
        return await self._request("/user", "CreateApiKey", {"name": name})

    async def user_delete_api_key(self, key_id: str) -> dict[str, Any]:
        """Delete an API key.

        Args:
            key_id: ID of the API key to delete

        Returns:
            Deletion confirmation
        """
        return await self._request("/user", "DeleteApiKey", {"id": key_id})

    # Read module methods
    async def read_get_deployment(self, deployment: str) -> dict[str, Any]:
        """Get deployment information.

        Args:
            deployment: Deployment ID

        Returns:
            Deployment information
        """
        return await self._request("/read", "GetDeployment", {"deployment": deployment})

    async def read_list_deployments(self) -> dict[str, Any]:
        """List all deployments.

        Returns:
            List of deployments
        """
        return await self._request("/read", "ListDeployments")

    async def read_get_build(self, build: str) -> dict[str, Any]:
        """Get build information.

        Args:
            build: Build ID

        Returns:
            Build information
        """
        return await self._request("/read", "GetBuild", {"build": build})

    async def read_list_builds(self) -> dict[str, Any]:
        """List all builds.

        Returns:
            List of builds
        """
        return await self._request("/read", "ListBuilds")

    async def read_get_stack(self, stack: str) -> dict[str, Any]:
        """Get stack information.

        Args:
            stack: Stack ID

        Returns:
            Stack information
        """
        return await self._request("/read", "GetStack", {"stack": stack})

    async def read_list_stacks(self) -> dict[str, Any]:
        """List all stacks.

        Returns:
            List of stacks
        """
        return await self._request("/read", "ListStacks")

    async def read_get_server(self, server: str) -> dict[str, Any]:
        """Get server information.

        Args:
            server: Server ID

        Returns:
            Server information
        """
        return await self._request("/read", "GetServer", {"server": server})

    async def read_list_servers(self) -> dict[str, Any]:
        """List all servers.

        Returns:
            List of servers
        """
        return await self._request("/read", "ListServers")

    def _extract_name_from_config(self, config: dict[str, Any], resource_type: str) -> tuple[str, dict[str, Any]]:
        """Extract 'name' from config dict for Komodo Create* operations.
        
        Komodo API expects 'name' as a separate field, not inside config.
        
        Args:
            config: Configuration dict that may contain 'name'
            resource_type: Type of resource (for error message)
            
        Returns:
            Tuple of (name, remaining_config)
            
        Raises:
            ValueError: If 'name' is not provided
        """
        if not isinstance(config, dict):
            raise ValueError(f"config must be a dict for creating a {resource_type}")
        
        # Make a copy to avoid mutating the original
        config_copy = dict(config)
        name = config_copy.pop("name", None)
        
        if not name:
            raise ValueError(f"'name' is required in config for creating a {resource_type}")
        
        return name, config_copy

    # Write module methods
    async def write_create_deployment(self, config: dict[str, Any]) -> dict[str, Any]:
        """Create a new deployment.

        Args:
            config: Deployment configuration (must include 'name' field)

        Returns:
            Created deployment information
        """
        name, remaining_config = self._extract_name_from_config(config, "deployment")
        return await self._request("/write", "CreateDeployment", {"name": name, "config": remaining_config})

    async def write_update_deployment(self, id: str, config: dict[str, Any]) -> dict[str, Any]:
        """Update a deployment.

        Args:
            id: Deployment ID
            config: Updated deployment configuration

        Returns:
            Updated deployment information
        """
        return await self._request("/write", "UpdateDeployment", {"id": id, "config": config})

    async def write_delete_deployment(self, id: str) -> dict[str, Any]:
        """Delete a deployment.

        Args:
            id: Deployment ID

        Returns:
            Deletion confirmation
        """
        return await self._request("/write", "DeleteDeployment", {"id": id})

    async def write_create_build(self, config: dict[str, Any]) -> dict[str, Any]:
        """Create a new build.

        Args:
            config: Build configuration (must include 'name' field)

        Returns:
            Created build information
        """
        name, remaining_config = self._extract_name_from_config(config, "build")
        return await self._request("/write", "CreateBuild", {"name": name, "config": remaining_config})

    async def write_update_build(self, id: str, config: dict[str, Any]) -> dict[str, Any]:
        """Update a build.

        Args:
            id: Build ID
            config: Updated build configuration

        Returns:
            Updated build information
        """
        return await self._request("/write", "UpdateBuild", {"id": id, "config": config})

    async def write_delete_build(self, id: str) -> dict[str, Any]:
        """Delete a build.

        Args:
            id: Build ID

        Returns:
            Deletion confirmation
        """
        return await self._request("/write", "DeleteBuild", {"id": id})

    async def write_create_stack(self, config: dict[str, Any]) -> dict[str, Any]:
        """Create a new stack.

        Args:
            config: Stack configuration (must include 'name' field)

        Returns:
            Created stack information
        """
        name, remaining_config = self._extract_name_from_config(config, "stack")
        return await self._request("/write", "CreateStack", {"name": name, "config": remaining_config})

    async def write_update_stack(self, id: str, config: dict[str, Any]) -> dict[str, Any]:
        """Update a stack.

        Args:
            id: Stack ID
            config: Updated stack configuration

        Returns:
            Updated stack information
        """
        return await self._request("/write", "UpdateStack", {"id": id, "config": config})

    async def write_delete_stack(self, id: str) -> dict[str, Any]:
        """Delete a stack.

        Args:
            id: Stack ID

        Returns:
            Deletion confirmation
        """
        return await self._request("/write", "DeleteStack", {"id": id})

    async def write_create_server(self, config: dict[str, Any]) -> dict[str, Any]:
        """Create a new server.

        Args:
            config: Server configuration (must include 'name' field)

        Returns:
            Created server information
        """
        name, remaining_config = self._extract_name_from_config(config, "server")
        return await self._request("/write", "CreateServer", {"name": name, "config": remaining_config})

    async def write_update_server(self, id: str, config: dict[str, Any]) -> dict[str, Any]:
        """Update a server.

        Args:
            id: Server ID
            config: Updated server configuration

        Returns:
            Updated server information
        """
        return await self._request("/write", "UpdateServer", {"id": id, "config": config})

    async def write_delete_server(self, id: str) -> dict[str, Any]:
        """Delete a server.

        Args:
            id: Server ID

        Returns:
            Deletion confirmation
        """
        return await self._request("/write", "DeleteServer", {"id": id})

    # Execute module methods
    async def execute_run_build(self, build: str, options: dict[str, Any] | None = None) -> dict[str, Any]:
        """Run a build.

        Args:
            build: Build ID
            options: Optional execution options

        Returns:
            Build execution result
        """
        params = {"build": build}
        if options:
            params["options"] = options
        return await self._request("/execute", "RunBuild", params, use_long_timeout=True)

    async def execute_run_deployment(self, deployment: str, options: dict[str, Any] | None = None) -> dict[str, Any]:
        """Run a deployment.

        Args:
            deployment: Deployment ID
            options: Optional execution options

        Returns:
            Deployment execution result
        """
        params = {"deployment": deployment}
        if options:
            params["options"] = options
        return await self._request("/execute", "RunDeployment", params, use_long_timeout=True)

    async def execute_stop_build(self, build: str) -> dict[str, Any]:
        """Stop a running build.

        Args:
            build: Build ID

        Returns:
            Stop confirmation
        """
        return await self._request("/execute", "StopBuild", {"build": build})

    async def execute_stop_deployment(self, deployment: str) -> dict[str, Any]:
        """Stop a running deployment.

        Args:
            deployment: Deployment ID

        Returns:
            Stop confirmation
        """
        return await self._request("/execute", "StopDeployment", {"deployment": deployment})

    # Terminal module methods
    async def terminal_execute_command(
        self,
        server: str,
        command: str,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Execute a command on a server via terminal.

        Args:
            server: Server ID
            command: Command to execute
            options: Optional execution options

        Returns:
            Command execution result
        """
        params = {"server": server, "command": command}
        if options:
            params["options"] = options
        return await self._request("/terminal", "ExecuteCommand", params)

    # Generic method for any request type
    async def request(
        self,
        module: str,
        request_type: str,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Make a generic request to Komodo API.

        Args:
            module: API module (auth, user, read, write, execute, terminal)
            request_type: Request type (e.g., 'GetDeployment', 'UpdateBuild')
            params: Request parameters

        Returns:
            API response as dictionary
        """
        path = f"/{module}"
        return await self._request(path, request_type, params)

