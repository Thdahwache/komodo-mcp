"""Tests for Komodo configuration management."""

import os
import pytest
from unittest.mock import patch

from komodo_mcp.config import KomodoConfig
from komodo_mcp.errors import KomodoConfigError


class TestKomodoConfig:
    """Test KomodoConfig class methods."""

    def test_init_valid(self):
        """Test valid configuration initialization."""
        config = KomodoConfig(
            address="https://komodo.example.com",
            api_key="test_key",
            api_secret="test_secret"
        )
        assert config.address == "https://komodo.example.com"
        assert config.api_key == "test_key"
        assert config.api_secret == "test_secret"

    def test_init_missing_address(self):
        """Test initialization with missing address."""
        with pytest.raises(KomodoConfigError, match="KOMODO_ADDRESS is required"):
            KomodoConfig(address="", api_key="key", api_secret="secret")

    def test_init_missing_api_key(self):
        """Test initialization with missing API key."""
        with pytest.raises(KomodoConfigError, match="KOMODO_API_KEY is required"):
            KomodoConfig(address="https://example.com", api_key="", api_secret="secret")

    def test_init_missing_api_secret(self):
        """Test initialization with missing API secret."""
        with pytest.raises(KomodoConfigError, match="KOMODO_API_SECRET is required"):
            KomodoConfig(address="https://example.com", api_key="key", api_secret="")

    def test_init_strips_trailing_slash(self):
        """Test that trailing slash is stripped from address."""
        config = KomodoConfig(
            address="https://komodo.example.com/",
            api_key="test_key",
            api_secret="test_secret"
        )
        assert config.address == "https://komodo.example.com"

    def test_from_dict_with_prefixed_keys(self):
        """Test from_dict with komodo_ prefixed keys."""
        params = {
            "komodo_address": "https://komodo.example.com",
            "komodo_api_key": "test_key",
            "komodo_api_secret": "test_secret"
        }
        config = KomodoConfig.from_dict(params)
        assert config.address == "https://komodo.example.com"
        assert config.api_key == "test_key"
        assert config.api_secret == "test_secret"

    def test_from_dict_with_unprefixed_keys(self):
        """Test from_dict with unprefixed keys."""
        params = {
            "address": "https://komodo.example.com",
            "api_key": "test_key",
            "api_secret": "test_secret"
        }
        config = KomodoConfig.from_dict(params)
        assert config.address == "https://komodo.example.com"
        assert config.api_key == "test_key"
        assert config.api_secret == "test_secret"

    def test_from_dict_missing_address(self):
        """Test from_dict with missing address."""
        params = {
            "api_key": "test_key",
            "api_secret": "test_secret"
        }
        with pytest.raises(KomodoConfigError, match="komodo_address or address parameter is required"):
            KomodoConfig.from_dict(params)

    def test_from_dict_missing_api_key(self):
        """Test from_dict with missing API key."""
        params = {
            "address": "https://komodo.example.com",
            "api_secret": "test_secret"
        }
        with pytest.raises(KomodoConfigError, match="komodo_api_key or api_key parameter is required"):
            KomodoConfig.from_dict(params)

    def test_from_dict_missing_api_secret(self):
        """Test from_dict with missing API secret."""
        params = {
            "address": "https://komodo.example.com",
            "api_key": "test_key"
        }
        with pytest.raises(KomodoConfigError, match="komodo_api_secret or api_secret parameter is required"):
            KomodoConfig.from_dict(params)

    @patch.dict(os.environ, {
        "KOMODO_ADDRESS": "https://env.example.com",
        "KOMODO_API_KEY": "env_key",
        "KOMODO_API_SECRET": "env_secret"
    })
    def test_from_env_valid(self):
        """Test from_env with valid environment variables."""
        config = KomodoConfig.from_env()
        assert config.address == "https://env.example.com"
        assert config.api_key == "env_key"
        assert config.api_secret == "env_secret"

    @patch.dict(os.environ, {}, clear=True)
    def test_from_env_missing_address(self):
        """Test from_env with missing address."""
        with pytest.raises(KomodoConfigError, match="KOMODO_ADDRESS environment variable is not set"):
            KomodoConfig.from_env()

    @patch.dict(os.environ, {"KOMODO_ADDRESS": "https://example.com"}, clear=True)
    def test_from_env_missing_api_key(self):
        """Test from_env with missing API key."""
        with pytest.raises(KomodoConfigError, match="KOMODO_API_KEY environment variable is not set"):
            KomodoConfig.from_env()

    @patch.dict(os.environ, {
        "KOMODO_ADDRESS": "https://example.com",
        "KOMODO_API_KEY": "key"
    }, clear=True)
    def test_from_env_missing_api_secret(self):
        """Test from_env with missing API secret."""
        with pytest.raises(KomodoConfigError, match="KOMODO_API_SECRET environment variable is not set"):
            KomodoConfig.from_env()

    def test_from_env_or_dict_prefers_dict(self):
        """Test from_env_or_dict prefers dict over environment variables."""
        params = {
            "address": "https://dict.example.com",
            "api_key": "dict_key",
            "api_secret": "dict_secret"
        }

        with patch.dict(os.environ, {
            "KOMODO_ADDRESS": "https://env.example.com",
            "KOMODO_API_KEY": "env_key",
            "KOMODO_API_SECRET": "env_secret"
        }):
            config = KomodoConfig.from_env_or_dict(params)
            assert config.address == "https://dict.example.com"
            assert config.api_key == "dict_key"
            assert config.api_secret == "dict_secret"

    def test_from_env_or_dict_falls_back_to_env(self):
        """Test from_env_or_dict falls back to environment when dict is invalid."""
        invalid_params = {"address": "https://dict.example.com"}  # missing api_key and api_secret

        with patch.dict(os.environ, {
            "KOMODO_ADDRESS": "https://env.example.com",
            "KOMODO_API_KEY": "env_key",
            "KOMODO_API_SECRET": "env_secret"
        }):
            config = KomodoConfig.from_env_or_dict(invalid_params)
            assert config.address == "https://env.example.com"
            assert config.api_key == "env_key"
            assert config.api_secret == "env_secret"

    def test_from_env_or_dict_both_invalid(self):
        """Test from_env_or_dict when both dict and env are invalid."""
        invalid_params = {"address": "https://dict.example.com"}  # missing api_key and api_secret

        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(KomodoConfigError, match="Configuration not provided"):
                KomodoConfig.from_env_or_dict(invalid_params)

    def test_from_env_or_dict_empty_params(self):
        """Test from_env_or_dict with None params."""
        with patch.dict(os.environ, {
            "KOMODO_ADDRESS": "https://env.example.com",
            "KOMODO_API_KEY": "env_key",
            "KOMODO_API_SECRET": "env_secret"
        }):
            config = KomodoConfig.from_env_or_dict(None)
            assert config.address == "https://env.example.com"
            assert config.api_key == "env_key"
            assert config.api_secret == "env_secret"
