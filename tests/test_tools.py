"""Tests for Komodo MCP tools."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from komodo_mcp.config import KomodoConfig
from komodo_mcp.context import set_config


class TestAuthTools:
    """Test authentication-related tools."""

    @pytest.fixture(autouse=True)
    def setup_config(self, valid_config):
        """Set up valid configuration for all tests."""
        set_config(valid_config)

    @pytest.mark.asyncio
    async def test_komodo_login_success(self):
        """Test successful login tool execution."""
        expected_response = {
            "token": "mock_token",
            "user": {"id": "user123", "username": "testuser"}
        }

        with patch('komodo_mcp.tools.auth.get_client') as mock_get_client:
            mock_client = MagicMock()
            mock_client.auth_login = AsyncMock(return_value=expected_response)
            mock_get_client.return_value = mock_client

            from komodo_mcp.tools.auth import login
            result = await login("testuser", "password123")

            assert result == expected_response
            mock_client.auth_login.assert_called_once_with("testuser", "password123")

    @pytest.mark.asyncio
    async def test_komodo_login_error(self):
        """Test login tool error handling."""
        with patch('komodo_mcp.tools.auth.get_client') as mock_get_client:
            mock_client = MagicMock()
            mock_client.auth_login = AsyncMock(side_effect=Exception("Login failed"))
            mock_get_client.return_value = mock_client

            from komodo_mcp.tools.auth import login

            with pytest.raises(Exception, match="Login failed"):
                await login("testuser", "wrongpassword")


class TestReadTools:
    """Test read operations tools."""

    @pytest.fixture(autouse=True)
    def setup_config(self, valid_config):
        """Set up valid configuration for all tests."""
        set_config(valid_config)

    @pytest.mark.asyncio
    async def test_komodo_list_deployments(self):
        """Test listing deployments tool."""
        expected_response = {
            "deployments": [
                {"id": "deploy1", "name": "test-deployment"},
                {"id": "deploy2", "name": "another-deployment"}
            ]
        }

        with patch('komodo_mcp.tools.read.get_client') as mock_get_client:
            mock_client = MagicMock()
            mock_client.read_list_deployments = AsyncMock(return_value=expected_response)
            mock_get_client.return_value = mock_client

            from komodo_mcp.tools.read import list_deployments
            result = await list_deployments()

            assert result == expected_response
            mock_client.read_list_deployments.assert_called_once()

    @pytest.mark.asyncio
    async def test_komodo_get_deployment(self):
        """Test getting specific deployment tool."""
        deployment_id = "deploy123"
        expected_response = {
            "id": deployment_id,
            "name": "test-deployment",
            "status": "running"
        }

        with patch('komodo_mcp.tools.read.get_client') as mock_get_client:
            mock_client = MagicMock()
            mock_client.read_get_deployment = AsyncMock(return_value=expected_response)
            mock_get_client.return_value = mock_client

            from komodo_mcp.tools.read import get_deployment
            result = await get_deployment(deployment_id)

            assert result == expected_response
            mock_client.read_get_deployment.assert_called_once_with(deployment_id)


class TestWriteTools:
    """Test write operations tools."""

    @pytest.fixture(autouse=True)
    def setup_config(self, valid_config):
        """Set up valid configuration for all tests."""
        set_config(valid_config)

    @pytest.mark.asyncio
    async def test_komodo_create_deployment(self):
        """Test creating deployment tool."""
        config = {
            "name": "new-deployment",
            "build": "build123",
            "server": "server456"
        }
        expected_response = {
            "id": "deploy789",
            "name": "new-deployment",
            "status": "created"
        }

        with patch('komodo_mcp.tools.write.get_client') as mock_get_client:
            mock_client = MagicMock()
            mock_client.write_create_deployment = AsyncMock(return_value=expected_response)
            mock_get_client.return_value = mock_client

            from komodo_mcp.tools.write import create_deployment
            result = await create_deployment(config)

            assert result == expected_response
            mock_client.write_create_deployment.assert_called_once_with(config)

    @pytest.mark.asyncio
    async def test_komodo_delete_deployment(self):
        """Test deleting deployment tool."""
        deployment_id = "deploy123"
        expected_response = {"message": "Deployment deleted successfully"}

        with patch('komodo_mcp.tools.write.get_client') as mock_get_client:
            mock_client = MagicMock()
            mock_client.write_delete_deployment = AsyncMock(return_value=expected_response)
            mock_get_client.return_value = mock_client

            from komodo_mcp.tools.write import delete_deployment
            result = await delete_deployment(deployment_id)

            assert result == expected_response
            mock_client.write_delete_deployment.assert_called_once_with(deployment_id)


class TestExecuteTools:
    """Test execute operations tools."""

    @pytest.fixture(autouse=True)
    def setup_config(self, valid_config):
        """Set up valid configuration for all tests."""
        set_config(valid_config)

    @pytest.mark.asyncio
    async def test_komodo_run_build(self):
        """Test running build tool."""
        build_id = "build123"
        options = {"environment": "production"}
        expected_response = {
            "build_id": build_id,
            "status": "running",
            "execution_id": "exec456"
        }

        with patch('komodo_mcp.tools.execute.get_client') as mock_get_client:
            mock_client = MagicMock()
            mock_client.execute_run_build = AsyncMock(return_value=expected_response)
            mock_get_client.return_value = mock_client

            from komodo_mcp.tools.execute import run_build
            result = await run_build(build_id, options)

            assert result == expected_response
            mock_client.execute_run_build.assert_called_once_with(build_id, options)

    @pytest.mark.asyncio
    async def test_komodo_run_build_no_options(self):
        """Test running build tool without options."""
        build_id = "build123"
        expected_response = {
            "build_id": build_id,
            "status": "running",
            "execution_id": "exec456"
        }

        with patch('komodo_mcp.tools.execute.get_client') as mock_get_client:
            mock_client = MagicMock()
            mock_client.execute_run_build = AsyncMock(return_value=expected_response)
            mock_get_client.return_value = mock_client

            from komodo_mcp.tools.execute import run_build
            result = await run_build(build_id, None)

            assert result == expected_response
            mock_client.execute_run_build.assert_called_once_with(build_id, None)


class TestTerminalTools:
    """Test terminal operations tools."""

    @pytest.fixture(autouse=True)
    def setup_config(self, valid_config):
        """Set up valid configuration for all tests."""
        set_config(valid_config)

    @pytest.mark.asyncio
    async def test_komodo_execute_command(self):
        """Test executing command on server."""
        server_id = "server123"
        command = "docker ps"
        options = {"timeout": 30}
        expected_response = {
            "stdout": "CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES\nabc123   nginx     nginx     2 hours ago   Up 2 hours   80/tcp    web-server",
            "stderr": "",
            "exit_code": 0
        }

        with patch('komodo_mcp.tools.terminal.get_client') as mock_get_client:
            mock_client = MagicMock()
            mock_client.terminal_execute_command = AsyncMock(return_value=expected_response)
            mock_get_client.return_value = mock_client

            from komodo_mcp.tools.terminal import execute_command
            result = await execute_command(server_id, command, options)

            assert result == expected_response
            mock_client.terminal_execute_command.assert_called_once_with(server_id, command, options)

    @pytest.mark.asyncio
    async def test_komodo_execute_command_no_options(self):
        """Test executing command on server without options."""
        server_id = "server123"
        command = "ls -la"
        expected_response = {
            "stdout": "total 8\ndrwxr-xr-x  2 user user 4096 Jan 1 12:00 .\ndrwxr-xr-x 10 user user 4096 Jan 1 12:00 ..",
            "stderr": "",
            "exit_code": 0
        }

        with patch('komodo_mcp.tools.terminal.get_client') as mock_get_client:
            mock_client = MagicMock()
            mock_client.terminal_execute_command = AsyncMock(return_value=expected_response)
            mock_get_client.return_value = mock_client

            from komodo_mcp.tools.terminal import execute_command
            result = await execute_command(server_id, command, None)

            assert result == expected_response
            mock_client.terminal_execute_command.assert_called_once_with(server_id, command, None)


class TestUserTools:
    """Test user management tools."""

    @pytest.fixture(autouse=True)
    def setup_config(self, valid_config):
        """Set up valid configuration for all tests."""
        set_config(valid_config)

    @pytest.mark.asyncio
    async def test_komodo_list_api_keys(self):
        """Test listing API keys tool."""
        expected_response = {
            "api_keys": [
                {"id": "key1", "name": "production-key", "created_at": "2024-01-01T00:00:00Z"},
                {"id": "key2", "name": "development-key", "created_at": "2024-01-02T00:00:00Z"}
            ]
        }

        with patch('komodo_mcp.tools.user.get_client') as mock_get_client:
            mock_client = MagicMock()
            mock_client.user_list_api_keys = AsyncMock(return_value=expected_response)
            mock_get_client.return_value = mock_client

            from komodo_mcp.tools.user import list_api_keys
            result = await list_api_keys()

            assert result == expected_response
            mock_client.user_list_api_keys.assert_called_once()

    @pytest.mark.asyncio
    async def test_komodo_create_api_key(self):
        """Test creating API key tool."""
        key_name = "new-test-key"
        expected_response = {
            "id": "key123",
            "name": key_name,
            "key": "komodo_abcdef123456",
            "secret": "secret789xyz",
            "created_at": "2024-01-03T00:00:00Z"
        }

        with patch('komodo_mcp.tools.user.get_client') as mock_get_client:
            mock_client = MagicMock()
            mock_client.user_create_api_key = AsyncMock(return_value=expected_response)
            mock_get_client.return_value = mock_client

            from komodo_mcp.tools.user import create_api_key
            result = await create_api_key(key_name)

            assert result == expected_response
            mock_client.user_create_api_key.assert_called_once_with(key_name)
