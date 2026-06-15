"""
Orchestrator Agent
==================
Coordinates all agents in the ecosystem in an autonomous loop.
Follows the autoresearch philosophy: autonomous, iterative, measurable.

The Orchestrator:
1. Checks session thresholds (SessionMonitor)
2. Triggers knowledge extraction (KnowledgeBuilder)  
3. Triggers improvement analysis (ImprovementEngine)
4. Generates reports (Reporter)
5. Saves everything to Obsidian vault
6. Enters cooldown and loops

Autoresearch Alignment:
- Like train.py's fixed-time loop, this runs on fixed intervals
- Like the experiment loop, it measures → acts → records
- Like the simplicity criterion, it avoids over-engineering
"""

import time
import signal
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional
from dataclasses import dataclass

from config import EcosystemConfig
from session_monitor import SessionMonitor, TriggerResult
from knowledge_builder import KnowledgeBuilder
from improvement_engine import ImprovementEngine, ImprovementCycleResult
from reporter import Reporter, Report

logger = logging.getLogger("agent-ecosystem")


@dataclass
class OrchestratorState:
    """Current state of the orchestrator."""
    status: str = "idle"  # idle, monitoring, processing, reporting
    cycles_completed: int = 0
    last_cycle_at: Optional[str] = None
    total_entries_created: int = 0
    total_improvements_applied: int = 0
    started_at: str = ""


class Orchestrator:
    """
    Main orchestrator that coordinates the agent ecosystem.
    
    Usage:
        config = EcosystemConfig()
        orch = Orchestrator(config)
        
        # Single check
        orch.run_cycle()
        
        # Or run as a daemon
        orch.run_daemon()
    """

    def __init__(self, config: EcosystemConfig):
        self.config = config
        self.state = OrchestratorState(started_at=datetime.now().isoformat())
        
        # Initialize agents
        self.session_monitor = SessionMonitor(config.session_monitor, config)
        self.knowledge_builder = KnowledgeBuilder(config.obsidian, config.knowledge)
        self.improvement_engine = ImprovementEngine(config.improvement, config)
        self.reporter = Reporter(config.obsidian)
        
        self._running = False
        self._setup_vault()

    def _setup_vault(self):
        """Ensure the Obsidian vault structure exists."""
        vault_path = Path(self.config.obsidian.vault_path)
        
        dirs = [
            vault_path / ".obsidian",
            vault_path / self.config.obsidian.wiki_dir,
            vault_path / self.config.obsidian.reports_dir,
            vault_path / self.config.obsidian.agents_dir,
            vault_path / self.config.obsidian.improvements_dir,
        ]
        
        for d in dirs:
            d.mkdir(parents=True, exist_ok=True)
        
        # Create Obsidian config if not exists
        app_json = vault_path / ".obsidian" / "app.json"
        if not app_json.exists():
            app_json.write_text('{\n  "defaultViewMode": "preview",\n  "livePreview": true\n}\n', encoding="utf-8")
        
        appearance = vault_path / ".obsidian" / "appearance.json"
        if not appearance.exists():
            appearance.write_text('{\n  "baseTheme": "dark",\n  "cssTheme": ""\n}\n', encoding="utf-8")

    def run_cycle(self, session_data: Optional[dict] = None) -> dict:
        """
        Run a single orchestrator cycle.
        
        Steps:
        1. Record session data (if provided)
        2. Check threshold
        3. If triggered: extract knowledge → analyze improvements → generate reports
        4. Save everything to vault
        
        Args:
            session_data: Optional session data to record
        Returns:
            Dict with cycle results
        """
        self.state.status = "monitoring"
        cycle_results = {
            "cycle_at": datetime.now().isoformat(),
            "trigger_result": None,
            "knowledge_entries": [],
            "improvement_result": None,
            "reports_saved": [],
        }
        
        # Step 1: Record session data if provided
        if session_data:
            self.session_monitor.record_session(session_data)
        
        # Step 2: Check threshold
        project_path = str(self.config.project_path) if self.config.project_path else None
        trigger = self.session_monitor.check_threshold(project_path)
        cycle_results["trigger_result"] = {
            "should_trigger": trigger.should_trigger,
            "total_hours": trigger.total_session_hours,
            "reason": trigger.reason,
        }
        
        if not trigger.should_trigger:
            self.state.status = "idle"
            logger.info(f"No trigger: {trigger.reason}")
            return cycle_results
        
        # Step 3: Triggered! Run the full cycle
        logger.info(f"Threshold triggered! {trigger.reason}")
        self.state.status = "processing"
        self.session_monitor.mark_improvement_triggered()
        
        # Step 3a: Extract knowledge from session records
        session_messages = self._extract_session_messages(trigger.session_records)
        new_entries = self.knowledge_builder.extract_from_session(
            session_messages, 
            f"auto-cycle-{self.state.cycles_completed}"
        )
        cycle_results["knowledge_entries"] = [
            {"title": e.title, "category": e.category} for e in new_entries
        ]
        self.state.total_entries_created += len(new_entries)
        
        # Step 3b: Analyze and apply improvements
        suggestions = self.improvement_engine.analyze_project()
        improvement_result = self.improvement_engine.apply_improvements(suggestions)
        cycle_results["improvement_result"] = {
            "suggestions_total": improvement_result.suggestions_total,
            "applied_count": improvement_result.applied_count,
            "discarded_count": improvement_result.discarded_count,
            "summary": improvement_result.summary,
        }
        self.state.total_improvements_applied += improvement_result.applied_count
        
        # Step 4: Build wiki pages
        self.knowledge_builder.build_wiki_pages()
        saved_pages = self.knowledge_builder.save_to_vault()
        logger.info(f"Saved {len(saved_pages)} wiki pages to vault")
        
        # Step 5: Generate reports
        self.state.status = "reporting"
        reports = self._generate_reports(trigger, improvement_result, new_entries)
        cycle_results["reports_saved"] = [
            {"title": r.title, "path": str(p)} for r, p in reports
        ]
        
        # Update state
        self.state.cycles_completed += 1
        self.state.last_cycle_at = datetime.now().isoformat()
        self.state.status = "idle"
        
        return cycle_results

    def _extract_session_messages(self, session_records: list) -> list[dict]:
        """
        Extract messages from session records for knowledge extraction.
        
        In a real implementation, this would use the OpenCode session APIs
        to read actual session messages. For the prototype, we simulate
        based on session metadata.
        """
        messages = []
        for record in session_records:
            # Create synthetic messages from session metadata
            messages.append({
                "role": "assistant",
                "content": (
                    f"Session {record.get('session_id', 'unknown')}: "
                    f"Duration {record.get('duration_hours', 0):.1f}h, "
                    f"{record.get('message_count', 0)} messages, "
                    f"Agents: {', '.join(record.get('agents_used', []))}. "
                    f"Architecture analysis performed with performance optimization insights."
                ),
            })
        return messages

    def _generate_reports(
        self,
        trigger: TriggerResult,
        improvement_result: ImprovementCycleResult,
        new_entries: list,
    ) -> list[tuple[Report, Path]]:
        """Generate and save all reports."""
        reports_saved = []
        session_summary = self.session_monitor.get_session_summary()
        
        # Improvement report
        from dataclasses import asdict
        imp_report = self.reporter.generate_improvement_report(
            asdict(improvement_result), session_summary
        )
        imp_path = self.reporter.save_report(imp_report)
        reports_saved.append((imp_report, imp_path))
        
        # Knowledge report
        knowledge_stats = self.knowledge_builder.get_stats()
        know_report = self.reporter.generate_knowledge_report(knowledge_stats, new_entries)
        know_path = self.reporter.save_report(know_report)
        reports_saved.append((know_report, know_path))
        
        # Session report
        sess_report = self.reporter.generate_session_report(
            session_summary, asdict(trigger)
        )
        sess_path = self.reporter.save_report(sess_report)
        reports_saved.append((sess_report, sess_path))
        
        # Ecosystem health
        improvement_stats = self.improvement_engine.get_stats()
        health_report = self.reporter.generate_ecosystem_health_report(
            session_summary, knowledge_stats, improvement_stats
        )
        health_path = self.reporter.save_report(health_report)
        reports_saved.append((health_report, health_path))
        
        return reports_saved

    def run_daemon(self, check_interval: Optional[int] = None):
        """
        Run the orchestrator as a daemon process.
        
        Args:
            check_interval: Override check interval in seconds
        """
        interval = check_interval or self.config.session_monitor.check_interval_seconds
        self._running = True
        
        logger.info(f"Orchestrator daemon started (check every {interval}s)")
        
        def signal_handler(signum, frame):
            logger.info("Received shutdown signal")
            self._running = False
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        while self._running:
            try:
                result = self.run_cycle()
                if result.get("trigger_result", {}).get("should_trigger"):
                    logger.info(f"Cycle completed: {result}")
            except Exception as e:
                logger.error(f"Cycle error: {e}")
            
            time.sleep(interval)
        
        logger.info("Orchestrator daemon stopped")

    def get_state(self) -> dict:
        """Get current orchestrator state."""
        return {
            "status": self.state.status,
            "cycles_completed": self.state.cycles_completed,
            "last_cycle_at": self.state.last_cycle_at,
            "total_entries_created": self.state.total_entries_created,
            "total_improvements_applied": self.state.total_improvements_applied,
            "started_at": self.state.started_at,
            "session_summary": self.session_monitor.get_session_summary(),
            "knowledge_stats": self.knowledge_builder.get_stats(),
            "improvement_stats": self.improvement_engine.get_stats(),
        }

    def stop(self):
        """Stop the daemon loop."""
        self._running = False


# CLI
if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(message)s")
    
    config = EcosystemConfig()
    orch = Orchestrator(config)
    
    if len(sys.argv) > 1 and sys.argv[1] == "daemon":
        orch.run_daemon()
    else:
        # Single cycle with test data
        test_session = {
            "session_id": "test-session-001",
            "project_path": str(config.project_path),
            "first": "2026-06-12T08:00:00",
            "last": "2026-06-12T10:30:00",
            "message_count": 200,
            "agents": ["build", "explore", "oracle"],
        }
        result = orch.run_cycle(session_data=test_session)
        print(json.dumps(result, indent=2, ensure_ascii=False))
