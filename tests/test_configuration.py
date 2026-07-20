"""Tests for configuration module."""

import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from seer.configuration import Config, get_config, save_config, ensure_workspace


def test_config_default_values():
    """Test that Config has correct default values."""
    config = Config()
    
    assert config.workspace_dir == Path.home() / ".seer"
    assert config.database_path == Path.home() / ".seer" / "seer.db"
    assert config.config_path == Path.home() / ".seer" / "config.toml"
    assert config.max_posts_per_account == 100
    assert config.max_images_per_account == 50
    assert config.default_retention_days == 90
    assert config.log_level == "INFO"
    assert config.log_file is None
    assert config.enable_ocr is False
    assert config.enable_nlp is False
    assert config.tesseract_path is None
    assert config.spacy_model is None


def test_config_custom_values():
    """Test that Config accepts custom values."""
    custom_workspace = Path("/tmp/test_seer")
    config = Config(
        workspace_dir=custom_workspace,
        max_posts_per_account=200,
        default_retention_days=180,
        log_level="DEBUG",
    )
    
    assert config.workspace_dir == custom_workspace
    assert config.max_posts_per_account == 200
    assert config.default_retention_days == 180
    assert config.log_level == "DEBUG"


def test_save_and_load_config():
    """Test saving and loading configuration."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)
        config_path = tmpdir_path / "config.toml"
        
        # Create and save config
        config = Config(
            workspace_dir=tmpdir_path,
            max_posts_per_account=150,
            default_retention_days=60,
        )
        config.config_path = config_path
        save_config(config)
        
        # Verify file was created
        assert config_path.exists()
        
        # Read the file to verify content
        import toml
        saved_data = toml.load(config_path)
        assert saved_data['max_posts_per_account'] == 150
        assert saved_data['default_retention_days'] == 60


def test_ensure_workspace():
    """Test that ensure_workspace creates necessary directories."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)
        
        with patch('seer.configuration.Path.home', return_value=tmpdir_path):
            workspace = ensure_workspace()
            
            assert workspace == tmpdir_path / ".seer"
            assert workspace.exists()
            assert (workspace / "projects").exists()
            assert (workspace / "evidence").exists()
            assert (workspace / "images").exists()
            assert (workspace / "screenshots").exists()
            assert (workspace / "imports").exists()
            assert (workspace / "exports").exists()
            assert (workspace / "reports").exists()
            assert (workspace / "scenarios").exists()
