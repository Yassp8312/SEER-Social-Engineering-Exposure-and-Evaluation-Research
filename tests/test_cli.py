"""Tests for CLI commands."""

import json
import tempfile
from pathlib import Path

import pytest
from typer.testing import CliRunner

from seer.cli.app import app

runner = CliRunner()


@pytest.fixture
def temp_workspace():
    """Create a temporary workspace for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)
        yield tmpdir_path


def test_cli_version():
    """Test that version command works."""
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.stdout


def test_cli_help():
    """Test that help command works."""
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "SEER" in result.stdout
    assert "init" in result.stdout


def test_init_command(temp_workspace):
    """Test init command."""
    # Mock the home directory to use temp workspace
    import seer.cli.app
    import seer.configuration
    
    original_home = Path.home
    Path.home = lambda: temp_workspace
    
    try:
        result = runner.invoke(app, ["init"])
        assert result.exit_code == 0
        assert "SEER initialized successfully" in result.stdout
        assert (temp_workspace / ".seer").exists()
        assert (temp_workspace / ".seer" / "seer.db").exists()
        assert (temp_workspace / ".seer" / "config.toml").exists()
    finally:
        Path.home = original_home


def test_project_create_command(temp_workspace):
    """Test project create command."""
    import seer.cli.app
    import seer.configuration
    
    original_home = Path.home
    Path.home = lambda: temp_workspace
    
    try:
        # First initialize
        runner.invoke(app, ["init"])
        
        # Create project
        result = runner.invoke(app, [
            "project", "create",
            "--name", "Test Project",
            "--responsible", "Test User",
            "--retention-days", "90"
        ])
        assert result.exit_code == 0
        assert "Project created successfully" in result.stdout
        assert "Test Project" in result.stdout
    finally:
        Path.home = original_home


def test_project_list_command(temp_workspace):
    """Test project list command."""
    import seer.cli.app
    import seer.configuration
    
    original_home = Path.home
    Path.home = lambda: temp_workspace
    
    try:
        # Initialize and create project
        runner.invoke(app, ["init"])
        runner.invoke(app, [
            "project", "create",
            "--name", "Test Project",
            "--responsible", "Test User"
        ])
        
        # List projects
        result = runner.invoke(app, ["project", "list"])
        assert result.exit_code == 0
        assert "Test Project" in result.stdout
    finally:
        Path.home = original_home


def test_account_add_command(temp_workspace):
    """Test account add command."""
    import seer.cli.app
    import seer.configuration
    
    original_home = Path.home
    Path.home = lambda: temp_workspace
    
    try:
        # Initialize and create project
        runner.invoke(app, ["init"])
        runner.invoke(app, [
            "project", "create",
            "--name", "Test Project",
            "--responsible", "Test User"
        ])
        
        # Add account
        result = runner.invoke(app, [
            "account", "add",
            "--project", "1",
            "--platform", "instagram",
            "--username", "test_user",
            "--type", "laboratory",
            "--authorized"
        ])
        assert result.exit_code == 0
        assert "Account added successfully" in result.stdout
        assert "test_user" in result.stdout
    finally:
        Path.home = original_home


def test_account_list_command(temp_workspace):
    """Test account list command."""
    import seer.cli.app
    import seer.configuration
    
    original_home = Path.home
    Path.home = lambda: temp_workspace
    
    try:
        # Initialize, create project and account
        runner.invoke(app, ["init"])
        runner.invoke(app, [
            "project", "create",
            "--name", "Test Project",
            "--responsible", "Test User"
        ])
        runner.invoke(app, [
            "account", "add",
            "--project", "1",
            "--platform", "instagram",
            "--username", "test_user",
            "--type", "laboratory"
        ])
        
        # List accounts
        result = runner.invoke(app, ["account", "list"])
        assert result.exit_code == 0
        assert "test_user" in result.stdout
    finally:
        Path.home = original_home


def test_import_json_command(temp_workspace):
    """Test import json command."""
    import seer.cli.app
    import seer.configuration
    
    original_home = Path.home
    Path.home = lambda: temp_workspace
    
    try:
        # Initialize, create project and account
        runner.invoke(app, ["init"])
        runner.invoke(app, [
            "project", "create",
            "--name", "Test Project",
            "--responsible", "Test User"
        ])
        runner.invoke(app, [
            "account", "add",
            "--project", "1",
            "--platform", "instagram",
            "--username", "test_user",
            "--type", "laboratory"
        ])
        
        # Create test JSON file
        test_data = {
            "items": [
                {
                    "content_type": "post",
                    "platform": "instagram",
                    "platform_id": "post_1",
                    "text": "Test post",
                    "published_at": "2026-07-01T10:00:00",
                }
            ]
        }
        test_file = temp_workspace / "test_import.json"
        with open(test_file, "w") as f:
            json.dump(test_data, f)
        
        # Import JSON
        result = runner.invoke(app, [
            "import", "json",
            "--project", "1",
            "--account", "1",
            "--file", str(test_file)
        ])
        assert result.exit_code == 0
        assert "Import completed" in result.stdout
        assert "Items imported: 1" in result.stdout
    finally:
        Path.home = original_home


def test_content_list_command(temp_workspace):
    """Test content list command."""
    import seer.cli.app
    import seer.configuration
    
    original_home = Path.home
    Path.home = lambda: temp_workspace
    
    try:
        # Initialize, create project, account and import content
        runner.invoke(app, ["init"])
        runner.invoke(app, [
            "project", "create",
            "--name", "Test Project",
            "--responsible", "Test User"
        ])
        runner.invoke(app, [
            "account", "add",
            "--project", "1",
            "--platform", "instagram",
            "--username", "test_user",
            "--type", "laboratory"
        ])
        
        test_data = {
            "items": [
                {
                    "content_type": "post",
                    "platform": "instagram",
                    "platform_id": "post_1",
                    "text": "Test post",
                    "published_at": "2026-07-01T10:00:00",
                }
            ]
        }
        test_file = temp_workspace / "test_import.json"
        with open(test_file, "w") as f:
            json.dump(test_data, f)
        
        runner.invoke(app, [
            "import", "json",
            "--project", "1",
            "--account", "1",
            "--file", str(test_file)
        ])
        
        # List content
        result = runner.invoke(app, ["content", "list", "--account", "1"])
        assert result.exit_code == 0
        assert "Test post" in result.stdout
    finally:
        Path.home = original_home


def test_content_list_json_output(temp_workspace):
    """Test content list with JSON output."""
    import seer.cli.app
    import seer.configuration
    
    original_home = Path.home
    Path.home = lambda: temp_workspace
    
    try:
        # Initialize, create project, account and import content
        runner.invoke(app, ["init"])
        runner.invoke(app, [
            "project", "create",
            "--name", "Test Project",
            "--responsible", "Test User"
        ])
        runner.invoke(app, [
            "account", "add",
            "--project", "1",
            "--platform", "instagram",
            "--username", "test_user",
            "--type", "laboratory"
        ])
        
        test_data = {
            "items": [
                {
                    "content_type": "post",
                    "platform": "instagram",
                    "platform_id": "post_1",
                    "text": "Test post",
                    "published_at": "2026-07-01T10:00:00",
                }
            ]
        }
        test_file = temp_workspace / "test_import.json"
        with open(test_file, "w") as f:
            json.dump(test_data, f)
        
        runner.invoke(app, [
            "import", "json",
            "--project", "1",
            "--account", "1",
            "--file", str(test_file)
        ])
        
        # List content with JSON output
        result = runner.invoke(app, ["content", "list", "--account", "1", "--json"])
        assert result.exit_code == 0
        
        # Verify JSON is valid
        content_json = json.loads(result.stdout)
        assert isinstance(content_json, list)
        assert len(content_json) == 1
        assert content_json[0]["text"] == "Test post"
    finally:
        Path.home = original_home


def test_profile_show_command(temp_workspace):
    """Test profile show command."""
    import seer.cli.app
    import seer.configuration
    
    original_home = Path.home
    Path.home = lambda: temp_workspace
    
    try:
        # Initialize, create project and account
        runner.invoke(app, ["init"])
        runner.invoke(app, [
            "project", "create",
            "--name", "Test Project",
            "--responsible", "Test User"
        ])
        runner.invoke(app, [
            "account", "add",
            "--project", "1",
            "--platform", "instagram",
            "--username", "test_user",
            "--type", "laboratory"
        ])
        
        # Show profile
        result = runner.invoke(app, ["profile", "show", "--account", "1"])
        assert result.exit_code == 0
        assert "PERFIL BÁSICO" in result.stdout
        assert "test_user" in result.stdout
    finally:
        Path.home = original_home


def test_invalid_command():
    """Test that invalid commands return error."""
    result = runner.invoke(app, ["invalid", "command"])
    assert result.exit_code != 0


def test_project_delete_without_confirmation(temp_workspace):
    """Test project delete without confirmation fails."""
    import seer.cli.app
    import seer.configuration
    
    original_home = Path.home
    Path.home = lambda: temp_workspace
    
    try:
        # Initialize and create project
        runner.invoke(app, ["init"])
        runner.invoke(app, [
            "project", "create",
            "--name", "Test Project",
            "--responsible", "Test User"
        ])
        
        # Try to delete without --yes flag (should fail or prompt)
        result = runner.invoke(app, ["project", "delete", "--id", "1"])
        # Should either fail or prompt for confirmation
        assert result.exit_code != 0 or "Are you sure" in result.stdout
    finally:
        Path.home = original_home
