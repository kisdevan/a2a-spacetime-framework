"""
Session Monitor Agent — Layer 1 & 2
====================================
세션 시간 추적 → 2시간 임계 초과 시 IMPROVEMENT 이벤트 발행.
Spacetime-anchor (Layer 2)로 메시지에 인과율 보장.
"""

import time
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from a2a.agent_base import A2AAgent
from a2a.protocol import A2AMessage, MessageType
from a2a.event_bus import A2AEventBus


class SessionMonitorAgent(A2AAgent):

    def __init__(self, bus: A2AEventBus, threshold_hours: float = 2.0, cooldown_hours: float = 4.0):
        super().__init__(
            name="SessionMonitor",
            description="Monitors session duration and triggers improvement cycles after 2h threshold",
            capabilities=["session-tracking", "threshold-detection", "spacetime-anchoring"],
            layer_tags=["L1", "L2"],
            bus=bus,
        )
        self.threshold_hours = threshold_hours
        self.cooldown_hours = cooldown_hours
        self.sessions: list[dict] = []
        self._state_file = Path.home() / ".cache" / "a2a-ecosystem" / "session_state.json"
        self._state_file.parent.mkdir(parents=True, exist_ok=True)
        self._load_state()
        self.on(MessageType.EVENT, self._on_event)

    def _load_state(self):
        if self._state_file.exists():
            data = json.loads(self._state_file.read_text(encoding="utf-8"))
            self.sessions = data.get("sessions", [])
            self._last_trigger = data.get("last_trigger")
        else:
            self._last_trigger = None

    def _save_state(self):
        self._state_file.write_text(json.dumps({
            "sessions": self.sessions,
            "last_trigger": self._last_trigger,
        }, ensure_ascii=False, indent=2), encoding="utf-8")

    def record_session(self, session_id: str, project: str, started: str, ended: str, messages: int = 0, agents: list = None):
        """Record a new session (called externally or via A2A message)."""
        try:
            s = datetime.fromisoformat(started)
            e = datetime.fromisoformat(ended)
            hours = (e - s).total_seconds() / 3600
        except (ValueError, TypeError):
            hours = 0.0

        record = {
            "session_id": session_id, "project": project,
            "started": started, "ended": ended,
            "hours": round(hours, 3), "messages": messages,
            "agents": agents or [],
        }
        self.sessions.append(record)
        self._save_state()

        # Announce to the network
        self.broadcast(MessageType.EVENT, {
            "event": "session_recorded",
            "session_id": session_id,
            "hours": round(hours, 3),
        })
        return record

    def get_total_hours(self) -> float:
        return round(sum(s.get("hours", 0) for s in self.sessions), 3)

    def check_threshold(self) -> bool:
        total = self.get_total_hours()
        triggered = total >= self.threshold_hours

        # Check cooldown
        if triggered and self._last_trigger:
            try:
                last = datetime.fromisoformat(self._last_trigger)
                if datetime.now() < last + timedelta(hours=self.cooldown_hours):
                    return False  # Still in cooldown
            except (ValueError, TypeError):
                pass
        return triggered

    def _on_event(self, msg: A2AMessage):
        """Handle incoming events."""
        payload = msg.payload
        if payload.get("event") == "session_submit":
            self.record_session(
                session_id=payload.get("session_id", ""),
                project=payload.get("project", ""),
                started=payload.get("started", ""),
                ended=payload.get("ended", ""),
                messages=payload.get("messages", 0),
                agents=payload.get("agents", []),
            )

    async def run(self):
        """Main loop: check threshold periodically."""
        self.announce()
        while True:
            if self.check_threshold():
                self._last_trigger = datetime.now().isoformat()
                self._save_state()
                # A2A broadcast: trigger improvement cycle
                self.broadcast(MessageType.EVENT, {
                    "event": "threshold_exceeded",
                    "total_hours": self.get_total_hours(),
                    "threshold": self.threshold_hours,
                    "sessions_count": len(self.sessions),
                })
                # Also attest to the network that this trigger is legitimate
                self.broadcast(MessageType.ATTEST, {
                    "action": "threshold_trigger",
                    "total_hours": self.get_total_hours(),
                })
            await asyncio.sleep(60)  # Check every minute


import asyncio
