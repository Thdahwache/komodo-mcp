"""Tests for KomodoInitMiddleware."""

import logging
import pytest
from unittest.mock import patch

from komodo_mcp.server import KomodoInitMiddleware
from komodo_mcp.config import KomodoConfig
from komodo_mcp.context import get_config, set_config
from komodo_mcp.errors import KomodoConfigError


class TestKomodoInitMiddleware:
    """Test KomodoInitMiddleware functionality."""

    @pytest.mark.asyncio
    async def test_on_initialize_with_valid_options(self, mock_initialize_request, mock_context, mock_call_next):
        """Test middleware with valid initializationOptions."""
        middleware = KomodoInitMiddleware()

        # Set up context with the mock request
        mock_context.message = mock_initialize_request

        # Call middleware
        result = await middleware.on_initialize(mock_context, mock_call_next)

        # Verify config was set
        config = get_config()
        assert isinstance(config, KomodoConfig)
        assert config.address == "https://komodo.example.com"
        assert config.api_key == "test_key"
        assert config.api_secret == "test_secret"

        # Verify call_next was called and result returned
        mock_call_next.assert_called_once_with(mock_context)
        assert result == "next_result"

    @pytest.mark.asyncio
    async def test_on_initialize_with_dict_params(self, mock_initialize_request_dict_params, mock_context, mock_call_next):
        """Test middleware with dict-style params (alternative pattern)."""
        middleware = KomodoInitMiddleware()

        # Set up context with the mock request
        mock_context.message = mock_initialize_request_dict_params

        # Call middleware
        result = await middleware.on_initialize(mock_context, mock_call_next)

        # Verify config was set
        config = get_config()
        assert isinstance(config, KomodoConfig)
        assert config.address == "https://komodo.example.com"
        assert config.api_key == "test_key"
        assert config.api_secret == "test_secret"

        # Verify call_next was called
        mock_call_next.assert_called_once_with(mock_context)

    @pytest.mark.asyncio
    async def test_on_initialize_no_options(self, mock_initialize_request_no_options, mock_context, mock_call_next):
        """Test middleware when no initializationOptions provided and no env vars."""
        middleware = KomodoInitMiddleware()

        # Set up context with the mock request
        mock_context.message = mock_initialize_request_no_options

        # Call middleware - should fail due to missing configuration
        with pytest.raises(Exception):  # KomodoConfigError
            await middleware.on_initialize(mock_context, mock_call_next)

        # Verify call_next was not called since initialization failed
        mock_call_next.assert_not_called()

    @pytest.mark.asyncio
    async def test_on_initialize_invalid_options(self, mock_context, mock_call_next):
        """Test middleware with invalid initializationOptions."""
        middleware = KomodoInitMiddleware()

        # Create request with invalid options (missing required fields)
        request = mock_context.message = type('MockRequest', (), {})()
        request.params = type('MockParams', (), {})()
        request.params.initializationOptions = {
            "address": "https://komodo.example.com"
            # missing api_key and api_secret
        }

        # Mock environment to have no valid config
        with patch.dict('os.environ', {}, clear=True):
            # Call middleware
            result = await middleware.on_initialize(mock_context, mock_call_next)

            # Config should not be set due to invalid options (middleware logs warning and continues)
            with pytest.raises(KomodoConfigError):
                get_config()

        # Verify call_next was called
        mock_call_next.assert_called_once_with(mock_context)

    @pytest.mark.asyncio
    async def test_on_initialize_no_params(self, mock_context, mock_call_next):
        """Test middleware when message has no params."""
        middleware = KomodoInitMiddleware()

        # Create request with no params
        request = mock_context.message = type('MockRequest', (), {})()

        # Mock environment to have no valid config
        with patch.dict('os.environ', {}, clear=True):
            # Call middleware
            result = await middleware.on_initialize(mock_context, mock_call_next)

            # Config should not be set (middleware logs warning and continues)
            with pytest.raises(KomodoConfigError):
                get_config()

        # Verify call_next was called
        mock_call_next.assert_called_once_with(mock_context)

    @pytest.mark.asyncio
    async def test_on_initialize_none_params(self, mock_context, mock_call_next):
        """Test middleware when params is None."""
        middleware = KomodoInitMiddleware()

        # Create request with None params
        request = mock_context.message = type('MockRequest', (), {})()
        request.params = None

        # Mock environment to have no valid config
        with patch.dict('os.environ', {}, clear=True):
            # Call middleware
            result = await middleware.on_initialize(mock_context, mock_call_next)

            # Config should not be set (middleware logs warning and continues)
            with pytest.raises(KomodoConfigError):
                get_config()

        # Verify call_next was called
        mock_call_next.assert_called_once_with(mock_context)
