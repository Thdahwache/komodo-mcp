"""Tests for Komodo MCP server."""

import pytest
from unittest.mock import patch

from komodo_mcp.server import server, KomodoInitMiddleware
from komodo_mcp.config import KomodoConfig


class TestKomodoMCPServer:
    """Test Komodo MCP server initialization and setup."""

    def test_server_initialization(self):
        """Test that server is properly initialized."""
        # Server should be a FastMCP instance
        assert hasattr(server, 'name')
        assert server.name == "Komodo MCP Server"

    def test_server_has_middleware(self):
        """Test that server has the KomodoInitMiddleware."""
        # Check that middleware is registered
        middleware_found = False
        for middleware in server.middleware:
            if isinstance(middleware, KomodoInitMiddleware):
                middleware_found = True
                break

        assert middleware_found, "KomodoInitMiddleware should be registered with the server"

    @pytest.mark.asyncio
    async def test_server_has_tools(self):
        """Test that server has expected MCP tools."""
        # Check that key tools are registered
        expected_tools = [
            "komodo_login",
            "komodo_list_api_keys",
            "komodo_get_deployment",
            "komodo_list_deployments",
            "komodo_create_deployment",
            "komodo_run_build",
            "komodo_execute_command"
        ]

        # Get all registered tool names
        tools = await server.get_tools()
        tool_names = list(tools.keys())

        for expected_tool in expected_tools:
            assert expected_tool in tool_names, f"Tool {expected_tool} should be registered"

    @pytest.mark.asyncio
    async def test_server_tool_count(self):
        """Test that server has expected number of tools."""
        # Should have 29 tools total (1 auth + 3 user + 8 read + 12 write + 4 execute + 1 terminal)
        # 1 auth: login
        # 3 user: list_api_keys, create_api_key, delete_api_key
        # 8 read: get/list for deployment, build, stack, server
        # 12 write: create/update/delete for deployment, build, stack, server (4 entities × 3 operations)
        # 4 execute: run/stop for build, deployment (2 entities × 2 operations)
        # 1 terminal: execute_command
        # Total: 1 + 3 + 8 + 12 + 4 + 1 = 29 tools

        expected_tool_count = 29
        tools = await server.get_tools()
        actual_tool_count = len(tools)
        assert actual_tool_count == expected_tool_count, f"Expected {expected_tool_count} tools, got {actual_tool_count}"

    @patch('komodo_mcp.main.server')
    def test_main_calls_server_run(self, mock_server):
        """Test that main() calls server.run()."""
        from komodo_mcp.main import main

        main()

        mock_server.run.assert_called_once()

    def test_server_imports_without_errors(self):
        """Test that server module can be imported without errors."""
        try:
            from komodo_mcp import server as server_module
            assert server_module is not None
        except ImportError as e:
            pytest.fail(f"Server module import failed: {e}")

    def test_middleware_import_without_errors(self):
        """Test that middleware can be imported without errors."""
        try:
            from komodo_mcp.server import KomodoInitMiddleware
            assert KomodoInitMiddleware is not None
        except ImportError as e:
            pytest.fail(f"Middleware import failed: {e}")
