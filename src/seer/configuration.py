"""Configuration management for SEER."""

import os
from pathlib import Path
from typing import Optional

import toml
from pydantic import BaseModel, ConfigDict, Field


class Config(BaseModel):
    """SEER configuration settings."""
    
    model_config = ConfigDict(arbitrary_types_allowed=True)

    workspace_dir: Path = Field(default_factory=lambda: Path.home() / ".seer")
    database_path: Path = Field(default_factory=lambda: Path.home() / ".seer" / "seer.db")
    config_path: Path = Field(default_factory=lambda: Path.home() / ".seer" / "config.toml")
    
    # Collection limits
    max_posts_per_account: int = 100
    max_images_per_account: int = 50
    
    # Retention
    default_retention_days: int = 90
    
    # Logging
    log_level: str = "INFO"
    log_file: Optional[Path] = None
    
    # Optional modules
    enable_ocr: bool = False
    enable_nlp: bool = False
    
    # Paths for external tools
    tesseract_path: Optional[str] = None
    spacy_model: Optional[str] = None


def get_config() -> Config:
    """Load configuration from file or create default."""
    config_path = Path.home() / ".seer" / "config.toml"
    
    if config_path.exists():
        config_data = toml.load(config_path)
        return Config(**config_data)
    
    return Config()


def save_config(config: Config) -> None:
    """Save configuration to file."""
    config_path = config.config_path
    config_path.parent.mkdir(parents=True, exist_ok=True)
    
    config_dict = config.model_dump()
    # Convert Path objects to strings for TOML serialization
    for key, value in config_dict.items():
        if isinstance(value, Path):
            config_dict[key] = str(value)
    
    with open(config_path, "w") as f:
        toml.dump(config_dict, f)


def ensure_workspace() -> Path:
    """Ensure workspace directory exists and return its path."""
    config = get_config()
    workspace = config.workspace_dir
    workspace.mkdir(parents=True, exist_ok=True)
    
    # Create subdirectories
    (workspace / "projects").mkdir(exist_ok=True)
    (workspace / "evidence").mkdir(exist_ok=True)
    (workspace / "images").mkdir(exist_ok=True)
    (workspace / "screenshots").mkdir(exist_ok=True)
    (workspace / "imports").mkdir(exist_ok=True)
    (workspace / "exports").mkdir(exist_ok=True)
    (workspace / "reports").mkdir(exist_ok=True)
    (workspace / "scenarios").mkdir(exist_ok=True)
    
    return workspace
