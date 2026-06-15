"""
Session Monitor Agent
=====================
Tracks OpenCode session usage time and triggers improvement cycles
when the 2-hour threshold is exceeded.

How it works:
1. Scans session history via OpenCode session APIs
2. Calculates cumulative session duration per project
3. Fires trigger when threshold is exceeded
4. Manages cooldown to avoid repeated triggers
"""

import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, asdict

from config import SessionMonitorConfig, EcosystemConfig


@dataclass
class SessionRecord:
    """A record of a tracked session."""
    session_id: str
    project_path: str
    started_at: str        # ISO 8601
    last_active_at: str    # ISO 8601
    duration_hours: float
    message_count: int
    agents_used: list
    triggered_improvement: bool = False


@dataclass 
class TriggerResult:
    """Result of a threshold check."""
    should_trigger: bool
    total_session_hours: float
    threshold_hours: float
    last_improvement_at: Optional[str]
    sessions_analyzed: int
    session_records: list
    reason: str


class SessionMonitor:
    """
    Monitors OpenCode sessions and triggers improvement cycles.
    
    Usage:
        monitor = SessionMonitor(config)
        result = monitor.check_threshold()
        if result.should_trigger:
            # Start improvement cycle
    """

    def __init__(self, config: SessionMonitorConfig, ecosystem_config: EcosystemConfig):
        self.config = config
        self.ecosystem_config = ecosystem_config
        self.data_dir = Path(config.session_data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.state_file = self.data_dir / "monitor_state.json"
        self._load_state()

    def _load_state(self):
        """Load persistent monitor state."""
        if self.state_file.exists():
            with open(self.state_file, "r", encoding="utf-8") as f:
                self.state = json.load(f)
        else:
            self.state = {
                "last_improvement_at": None,
                "total_triggers": 0,
                "session_records": [],
            }

    def _save_state(self):
        """Persist monitor state."""
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2, ensure_ascii=False)

    def record_session(self, session_data: dict) -> SessionRecord:
        """
        Record a session from OpenCode session info.
        
        Args:
            session_data: Dict with session_id, date_range, message_count, agents
        Returns:
            SessionRecord with calculated duration
        """
        # Parse date range
        first = session_data.get("first", "")
        last = session_data.get("last", "")
        
        try:
            started = datetime.fromisoformat(first.replace("Z", "+00:00"))
            ended = datetime.fromisoformat(last.replace("Z", "+00:00"))
            duration = (ended - started).total_seconds() / 3600  # hours
        except (ValueError, TypeError):
            duration = 0.0

        record = SessionRecord(
            session_id=session_data.get("session_id", ""),
            project_path=session_data.get("project_path", ""),
            started_at=first,
            last_active_at=last,
            duration_hours=round(duration, 3),
            message_count=session_data.get("message_count", 0),
            agents_used=session_data.get("agents", []),
        )
        
        # Append to state
        existing_ids = {r["session_id"] for r in self.state["session_records"]}
        if record.session_id not in existing_ids:
            self.state["session_records"].append(asdict(record))
            self._save_state()
        
        return record

    def get_cumulative_hours(self, project_path: Optional[str] = None) -> float:
        """Calculate total session hours, optionally filtered by project."""
        total = 0.0
        for record in self.state["session_records"]:
            if project_path and record.get("project_path") != project_path:
                continue
            total += record.get("duration_hours", 0.0)
        return round(total, 3)

    def check_threshold(self, project_path: Optional[str] = None) -> TriggerResult:
        """
        Check if the improvement threshold has been exceeded.
        
        Args:
            project_path: Optional project path to filter sessions
        Returns:
            TriggerResult indicating whether to start improvement cycle
        """
        total_hours = self.get_cumulative_hours(project_path)
        threshold = self.config.threshold_hours
        
        # Check cooldown
        last_improvement = self.state.get("last_improvement_at")
        cooldown_active = False
        if last_improvement:
            try:
                last_dt = datetime.fromisoformat(last_improvement)
                cooldown_end = last_dt + timedelta(hours=self.config.cooldown_hours)
                cooldown_active = datetime.now(cooldown_end.tzinfo) < cooldown_end if hasattr(cooldown_end, 'tzinfo') else datetime.now() < cooldown_end.replace(tzinfo=None)
            except (ValueError, TypeError):
                cooldown_active = False

        should_trigger = (
            total_hours >= threshold 
            and not cooldown_active
            and total_hours > 0
        )

        if cooldown_active and total_hours >= threshold:
            reason = f"Threshold met ({total_hours:.1f}h >= {threshold:.1f}h) but cooldown active until {cooldown_end}"
        elif total_hours >= threshold:
            reason = f"Threshold exceeded: {total_hours:.1f}h >= {threshold:.1f}h"
        else:
            reason = f"Below threshold: {total_hours:.1f}h < {threshold:.1f}h"

        return TriggerResult(
            should_trigger=should_trigger,
            total_session_hours=total_hours,
            threshold_hours=threshold,
            last_improvement_at=last_improvement,
            sessions_analyzed=len(self.state["session_records"]),
            session_records=self.state["session_records"],
            reason=reason,
        )

    def mark_improvement_triggered(self):
        """Mark that an improvement cycle was triggered."""
        self.state["last_improvement_at"] = datetime.now().isoformat()
        self.state["total_triggers"] = self.state.get("total_triggers", 0) + 1
        self._save_state()

    def get_session_summary(self) -> dict:
        """Get a summary of all tracked sessions."""
        records = self.state.get("session_records", [])
        total_hours = sum(r.get("duration_hours", 0) for r in records)
        total_messages = sum(r.get("message_count", 0) for r in records)
        all_agents = set()
        for r in records:
            all_agents.update(r.get("agents_used", []))
        
        return {
            "total_sessions": len(records),
            "total_hours": round(total_hours, 2),
            "total_messages": total_messages,
            "unique_agents": sorted(all_agents),
            "total_triggers": self.state.get("total_triggers", 0),
            "last_improvement": self.state.get("last_improvement_at"),
        }


# CLI utility for testing
if __name__ == "__main__":
    from config import EcosystemConfig
    config = EcosystemConfig()
    monitor = SessionMonitor(config.session_monitor, config)
    
    # Simulate a session record
    test_session = {
        "session_id": "test_001",
        "project_path": str(config.project_path),
        "first": "2026-06-12T10:00:00",
        "last": "2026-06-12T12:30:00",
        "message_count": 150,
        "agents": ["build", "explore", "oracle"],
    }
    record = monitor.record_session(test_session)
    print(f"Recorded session: {record.duration_hours}h")
    
    result = monitor.check_threshold(str(config.project_path))
    print(f"Trigger: {result.should_trigger}")
    print(f"Reason: {result.reason}")
    print(f"Summary: {monitor.get_session_summary()}")
