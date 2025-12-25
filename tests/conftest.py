"""Pytest fixtures and configuration for tests."""

import os
import pytest
from unittest.mock import MagicMock, AsyncMock

from komodo_mcp.config import KomodoConfig
from komodo_mcp.context import clear_config


@pytest.fixture(autouse=True)
def clear_server_config():
    """Clear server configuration before each test."""
    clear_config()
    yield


@pytest.fixture
def valid_config():
    """Return a valid KomodoConfig instance."""
    return KomodoConfig(
        address="https://komodo.example.com",
        api_key="test_api_key",
        api_secret="test_api_secret"
    )


@pytest.fixture
def mock_initialize_request():
    """Mock MCP InitializeRequest with initializationOptions."""
    request = MagicMock()
    request.params = MagicMock()
    request.params.initializationOptions = {
        "komodo_address": "https://komodo.example.com",
        "komodo_api_key": "test_key",
        "komodo_api_secret": "test_secret"
    }
    return request


@pytest.fixture
def mock_initialize_request_no_options():
    """Mock MCP InitializeRequest without initializationOptions."""
    request = MagicMock()
    request.params = MagicMock()
    request.params.initializationOptions = None
    return request


@pytest.fixture
def mock_initialize_request_dict_params():
    """Mock MCP InitializeRequest with dict params (alternative pattern)."""
    request = MagicMock()
    request.params = {
        "initializationOptions": {
            "address": "https://komodo.example.com",
            "api_key": "test_key",
            "api_secret": "test_secret"
        }
    }
    return request


@pytest.fixture
def mock_context():
    """Mock middleware context."""
    context = MagicMock()
    return context


@pytest.fixture
def mock_call_next():
    """Mock call_next function for middleware."""
    return AsyncMock(return_value="next_result")
