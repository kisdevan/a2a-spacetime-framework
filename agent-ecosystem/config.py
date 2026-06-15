"""
Configuration module for the Agent Ecosystem.
All settings are centralized here with sensible defaults.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


# Base paths
PROJECT_ROOT = Path(__file__).parent.parent
ECOSYSTEM_ROOT = Path(__file__).parent
OBSIDIAN_VAULT = ECOSYSTEM_ROOT / "obsidian-vault"


@dataclass
class SessionMonitorConfig:
    """Session monitoring settings."""
    threshold_hours: float = 2.0          # Trigger after this many hours
    check_interval_seconds: int = 300     # Check every 5 minutes
    session_data_dir: Path = field(
        default_factory=lambda: Path.home() / ".cache" / "agent-ecosystem" / "sessions"
    )
    cooldown_hours: float = 4.0           # Don't re-trigger for this long after last run


@dataclass
class ObsidianConfig:
    """Obsidian vault settings."""
    vault_path: Path = field(default_factory=lambda: OBSIDIAN_VAULT)
    vault_id: str = "d58ac76245e1ab9c"
    wiki_dir: str = "wiki"                # Wiki pages subdirectory
    templates_dir: str = "templates"       # Template pages
    reports_dir: str = "reports"           # Generated reports
    agents_dir: str = "agents"             # Agent documentation
    improvements_dir: str = "improvements" # Improvement logs


@dataclass
class KnowledgeBuilderConfig:
    """Knowledge extraction settings."""
    max_sessions_to_analyze: int = 10      # How many recent sessions to process
    min_insight_length: int = 50           # Minimum chars for a knowledge entry
    categories: list = field(default_factory=lambda: [
        "architecture",       # System architecture decisions
        "patterns",           # Code patterns discovered
        "performance",        # Performance insights
        "debugging",          # Debugging techniques
        "research",           # Research findings
        "methodology",        # Research methodology insights
    ])


@dataclass
class ImprovementConfig:
    """Self-improvement engine settings."""
    target_files: list = field(default_factory=lambda: [
        "train.py",           # Main training script
        "prepare.py",         # Data preparation (read-only, but can suggest)
        "program.md",         # Agent instructions
    ])
    max_suggestions: int = 5             # Max improvements per cycle
    auto_apply_safe: bool = True         # Auto-apply safe improvements
    backup_before_change: bool = True    # Create backups before modifications
    improvement_log: Path = field(
        default_factory=lambda: ECOSYSTEM_ROOT / "improvements.jsonl"
    )


@dataclass
class EcosystemConfig:
    """Master configuration."""
    session_monitor: SessionMonitorConfig = field(default_factory=SessionMonitorConfig)
    obsidian: ObsidianConfig = field(default_factory=ObsidianConfig)
    knowledge: KnowledgeBuilderConfig = field(default_factory=KnowledgeBuilderConfig)
    improvement: ImprovementConfig = field(default_factory=ImprovementConfig)
    project_path: Path = field(default_factory=lambda: PROJECT_ROOT / "autoresearch")
    log_level: str = "INFO"
    dry_run: bool = False                 # If True, don't write files, just report

    @classmethod
    def from_dict(cls, d: dict) -> "EcosystemConfig":
        """Create config from dictionary, merging with defaults."""
        config = cls()
        if "session_monitor" in d:
            for k, v in d["session_monitor"].items():
                if hasattr(config.session_monitor, k):
                    setattr(config.session_monitor, k, v)
        if "obsidian" in d:
            for k, v in d["obsidian"].items():
                if hasattr(config.obsidian, k):
                    setattr(config.obsidian, k, v)
        if "knowledge" in d:
            for k, v in d["knowledge"].items():
                if hasattr(config.knowledge, k):
                    setattr(config.knowledge, k, v)
        if "improvement" in d:
            for k, v in d["improvement"].items():
                if hasattr(config.improvement, k):
                    setattr(config.improvement, k, v)
        return config
