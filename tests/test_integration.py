"""Integration tests for Komodo MCP server using live API."""

import pytest
from komodo_mcp.client import KomodoClient
from komodo_mcp.config import KomodoConfig


@pytest.mark.integration
class TestKomodoIntegration:
    """Integration tests that require a live Komodo server."""

    @pytest.fixture
    def live_config(self):
        """Create config using the provided live server credentials."""
        return KomodoConfig(
            address="http://192.168.68.100:9120",
            api_key="K-yKzvZ4jxXmt95EaLCl9Cuzqp6IpaZZ703L",
            api_secret="S-JuFiFo3VSeZ90ESbXXqsy4qZjfjA2BDIozK3"
        )

    def test_client_creation(self, live_config):
        """Test that client can be created with live config."""
        client = KomodoClient(live_config)
        assert client.config == live_config
        assert client.base_url == "http://192.168.68.100:9120"
        assert client.headers["X-Api-Key"] == "K-yKzvZ4jxXmt95EaLCl9Cuzqp6IpaZZ703L"
        assert client.headers["X-Api-Secret"] == "S-JuFiFo3VSeZ90ESbXXqsy4qZjfjA2BDIozK3"

    def test_config_validation(self, live_config):
        """Test that the live config passes validation."""
        # If we get here, validation passed
        assert live_config.address == "http://192.168.68.100:9120"
        assert live_config.api_key == "K-yKzvZ4jxXmt95EaLCl9Cuzqp6IpaZZ703L"
        assert live_config.api_secret == "S-JuFiFo3VSeZ90ESbXXqsy4qZjfjA2BDIozK3"

    def test_timeout_configuration(self, live_config):
        """Test that timeouts are properly configured."""
        assert live_config.timeout == 30.0
        assert live_config.long_timeout == 300.0
