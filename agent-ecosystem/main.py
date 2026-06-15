#!/usr/bin/env python3
"""
Agent Ecosystem - Main Entry Point
===================================
A self-improving agent ecosystem for the Autoresearch project.

Commands:
    python main.py status          - Show ecosystem status
    python main.py check           - Run a single threshold check
    python main.py cycle           - Run a single improvement cycle
    python main.py daemon          - Run as a background daemon
    python main.py record <json>   - Record a session manually
    python main.py wiki            - Build wiki from existing data
    python main.py report          - Generate ecosystem health report
    python main.py init            - Initialize the vault and config

Usage:
    # Initialize
    python main.py init

    # Record a 2.5 hour session
    python main.py record '{"session_id":"s1","project_path":".","first":"2026-06-12T10:00:00","last":"2026-06-12T12:30:00","message_count":150,"agents":["build","explore"]}'

    # Check if threshold is met
    python main.py check

    # Run a full cycle (if threshold met)
    python main.py cycle

    # See overall status
    python main.py status
"""

import sys
import json
import logging
from pathlib import Path

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from config import EcosystemConfig
from orchestrator import Orchestrator


def setup_logging(verbose: bool = False):
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def cmd_init(config: EcosystemConfig):
    """Initialize the agent ecosystem."""
    print("Initializing Agent Ecosystem...")
    
    # Create directories
    vault_path = Path(config.obsidian.vault_path)
    vault_path.mkdir(parents=True, exist_ok=True)
    
    orch = Orchestrator(config)
    
    print(f"  Vault: {vault_path}")
    print(f"  Project: {config.project_path}")
    print(f"  Threshold: {config.session_monitor.threshold_hours}h")
    print(f"  Cooldown: {config.session_monitor.cooldown_hours}h")
    print(f"  Vault ID: {config.obsidian.vault_id}")
    print("  Done!")


def cmd_status(config: EcosystemConfig):
    """Show ecosystem status."""
    orch = Orchestrator(config)
    state = orch.get_state()
    
    print("\n" + "=" * 60)
    print("  Agent Ecosystem Status")
    print("=" * 60)
    print(f"  Status: {state['status']}")
    print(f"  Cycles Completed: {state['cycles_completed']}")
    print(f"  Started At: {state['started_at']}")
    if state.get("last_cycle_at"):
        print(f"  Last Cycle: {state['last_cycle_at']}")
    print(f"  Knowledge Entries: {state['total_entries_created']}")
    print(f"  Improvements Applied: {state['total_improvements_applied']}")
    
    session = state.get("session_summary", {})
    print(f"\n  Sessions: {session.get('total_sessions', 0)}")
    print(f"  Total Hours: {session.get('total_hours', 0):.1f}h")
    print(f"  Total Messages: {session.get('total_messages', 0)}")
    
    knowledge = state.get("knowledge_stats", {})
    print(f"\n  Knowledge Entries: {knowledge.get('total_entries', 0)}")
    print(f"  Wiki Pages: {knowledge.get('total_pages', 0)}")
    
    improvements = state.get("improvement_stats", {})
    print(f"\n  Total Improvements: {improvements.get('total_improvements', 0)}")
    print("=" * 60 + "\n")


def cmd_check(config: EcosystemConfig):
    """Run a threshold check."""
    orch = Orchestrator(config)
    project_path = str(config.project_path) if config.project_path else None
    result = orch.session_monitor.check_threshold(project_path)
    
    print(f"\n  Threshold Check Result:")
    print(f"  Should Trigger: {'YES' if result.should_trigger else 'NO'}")
    print(f"  Total Hours: {result.total_session_hours:.1f}h / {result.threshold_hours:.1f}h")
    print(f"  Sessions Analyzed: {result.sessions_analyzed}")
    print(f"  Reason: {result.reason}")
    if result.last_improvement_at:
        print(f"  Last Improvement: {result.last_improvement_at}")
    print()


def cmd_cycle(config: EcosystemConfig, session_data: dict = None):
    """Run a single improvement cycle."""
    orch = Orchestrator(config)
    result = orch.run_cycle(session_data)
    
    print("\n  Cycle Results:")
    trigger = result.get("trigger_result", {})
    print(f"  Triggered: {trigger.get('should_trigger', False)}")
    print(f"  Reason: {trigger.get('reason', 'N/A')}")
    
    entries = result.get("knowledge_entries", [])
    print(f"  New Knowledge: {len(entries)} entries")
    for e in entries:
        print(f"    - [{e['category']}] {e['title']}")
    
    imp = result.get("improvement_result")
    if imp:
        print(f"  Improvements: {imp.get('applied_count', 0)} applied, {imp.get('discarded_count', 0)} discarded")
    
    reports = result.get("reports_saved", [])
    print(f"  Reports Saved: {len(reports)}")
    for r in reports:
        print(f"    - {r['title']}")
    print()


def cmd_record(config: EcosystemConfig, json_str: str):
    """Record a session manually."""
    try:
        data = json.loads(json_str)
    except json.JSONDecodeError as e:
        print(f"  Error: Invalid JSON - {e}")
        return
    
    orch = Orchestrator(config)
    record = orch.session_monitor.record_session(data)
    
    print(f"\n  Session Recorded:")
    print(f"  ID: {record.session_id}")
    print(f"  Duration: {record.duration_hours:.1f}h")
    print(f"  Messages: {record.message_count}")
    print(f"  Agents: {', '.join(record.agents_used)}")
    
    # Auto-check after recording
    result = orch.session_monitor.check_threshold(record.project_path)
    print(f"  Threshold: {result.total_session_hours:.1f}h / {result.threshold_hours:.1f}h ({'TRIGGER!' if result.should_trigger else 'not yet'})")
    print()


def cmd_wiki(config: EcosystemConfig):
    """Build wiki from existing knowledge."""
    from knowledge_builder import KnowledgeBuilder
    
    builder = KnowledgeBuilder(config.obsidian, config.knowledge)
    
    # Add some foundational knowledge if empty
    if not builder.entries:
        print("  Initializing wiki with foundational knowledge...")
        builder.extract_from_text(
            "The autoresearch project is an autonomous AI research framework created by Karpathy. "
            "It uses a single GPU training setup where an AI agent experiments with model architectures "
            "overnight, modifying code, training for 5 minutes, checking results, and iterating.",
            "Autoresearch Overview",
            "research",
            "foundation",
        )
        builder.extract_from_text(
            "The 5-Layer Architecture Stack: 1) Ontological (Mitdasein & A2A), "
            "2) Physical/Cryptographic (PoTG), 3) Software Architecture (EDA), "
            "4) Socio-Political (MACI Governance), 5) Human Anchor (PoHP). "
            "Each layer has theoretical foundations and practical engineering patches.",
            "Web3 A2A AI Framework Architecture",
            "architecture",
            "framework-doc",
        )
        builder.extract_from_text(
            "Key metrics: val_bpb (validation bits per byte) is the primary metric. "
            "Lower is better. Training runs for fixed 5 minutes. "
            "VRAM is a soft constraint. Simplicity is preferred over marginal gains.",
            "Training Metrics and Evaluation",
            "performance",
            "methodology",
        )
    
    pages = builder.build_wiki_pages()
    saved = builder.save_to_vault()
    
    print(f"\n  Wiki Built:")
    print(f"  Pages: {len(pages)}")
    print(f"  Saved: {len(saved)} files")
    print(f"  Vault: {config.obsidian.vault_path}")
    print()


def cmd_report(config: EcosystemConfig):
    """Generate ecosystem health report."""
    from reporter import Reporter
    
    orch = Orchestrator(config)
    state = orch.get_state()
    
    reporter = Reporter(config.obsidian)
    report = reporter.generate_ecosystem_health_report(
        state.get("session_summary", {}),
        state.get("knowledge_stats", {}),
        state.get("improvement_stats", {}),
    )
    path = reporter.save_report(report)
    
    print(f"\n  Report Generated: {path}")
    print()


def cmd_daemon(config: EcosystemConfig):
    """Run as a daemon."""
    orch = Orchestrator(config)
    print(f"  Starting daemon (check every {config.session_monitor.check_interval_seconds}s)...")
    print(f"  Press Ctrl+C to stop")
    orch.run_daemon()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)
    
    verbose = "--verbose" in sys.argv or "-v" in sys.argv
    dry_run = "--dry-run" in sys.argv
    
    setup_logging(verbose)
    
    config = EcosystemConfig(dry_run=dry_run)
    
    command = sys.argv[1]
    
    if command == "init":
        cmd_init(config)
    elif command == "status":
        cmd_status(config)
    elif command == "check":
        cmd_check(config)
    elif command == "cycle":
        session_data = None
        if len(sys.argv) > 2:
            try:
                session_data = json.loads(sys.argv[2])
            except json.JSONDecodeError:
                pass
        cmd_cycle(config, session_data)
    elif command == "record":
        if len(sys.argv) < 3:
            print("  Usage: python main.py record '<json>'")
            sys.exit(1)
        cmd_record(config, sys.argv[2])
    elif command == "wiki":
        cmd_wiki(config)
    elif command == "report":
        cmd_report(config)
    elif command == "daemon":
        cmd_daemon(config)
    else:
        print(f"  Unknown command: {command}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
