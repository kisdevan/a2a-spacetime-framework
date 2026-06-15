"""
Reporter Agent — Layer 3 & 4
=============================
에이전트 활동 보고서 생성 → Obsidian + 네트워크에 브로드캐스트.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

from a2a.agent_base import A2AAgent
from a2a.protocol import A2AMessage, MessageType
from a2a.event_bus import A2AEventBus


class ReporterAgent(A2AAgent):

    def __init__(self, bus: A2AEventBus, vault_path: str):
        super().__init__(
            name="Reporter",
            description="Generates reports on ecosystem activity, improvements, and health",
            capabilities=["report-generation", "obsidian-reporting", "health-scoring"],
            layer_tags=["L3", "L4"],
            bus=bus,
        )
        self.vault_path = Path(vault_path)
        (self.vault_path / "reports").mkdir(parents=True, exist_ok=True)
        self.on(MessageType.EVENT, self._on_event)
        self.on(MessageType.IMPROVEMENT, self._on_improvement)
        self.on(MessageType.REPORT, self._on_report)

    def _on_event(self, msg: A2AMessage):
        p = msg.payload
        if p.get("event") == "threshold_exceeded":
            self._generate_trigger_report(p)
        elif p.get("event") == "wiki_updated":
            self._generate_knowledge_report(p)

    def _on_improvement(self, msg: A2AMessage):
        if msg.payload.get("action") == "cycle_complete":
            self._generate_improvement_report(msg.payload)

    def _on_report(self, msg: A2AMessage):
        if msg.payload.get("action") == "request_health":
            stats = self.bus.get_stats()
            report = self._build_health_report(stats)
            self.send(MessageType.REPORT, report, recipient=msg.sender_did)

    def _generate_trigger_report(self, payload: dict):
        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        lines = [
            f"---\ntags: [report, trigger]\ngenerated: {ts}\n---\n",
            f"# ⚡ Threshold Trigger Report\n",
            f"**Time**: {ts}",
            f"**Total Hours**: {payload.get('total_hours', 0):.1f}h",
            f"**Threshold**: {payload.get('threshold', 0):.1f}h",
            f"**Sessions**: {payload.get('sessions_count', 0)}\n",
        ]
        self._save_report("Trigger", ts, lines)

    def _generate_improvement_report(self, payload: dict):
        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        lines = [
            f"---\ntags: [report, improvement]\ngenerated: {ts}\n---\n",
            f"# 🔧 Improvement Report\n",
            f"**Suggestions**: {payload.get('suggestions', 0)}",
            f"**Applied**: {payload.get('applied', 0)}\n",
            "## Details\n",
        ]
        for d in payload.get("details", []):
            lines.append(f"- [{d.get('risk', '?').upper()}] {d.get('title', '?')}")
        self._save_report("Improvement", ts, lines)

    def _generate_knowledge_report(self, payload: dict):
        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        lines = [
            f"---\ntags: [report, knowledge]\ngenerated: {ts}\n---\n",
            f"# 📚 Knowledge Report\n",
            f"**Total Entries**: {payload.get('total_entries', 0)}",
            f"**Categories**: {', '.join(payload.get('categories', []))}\n",
        ]
        self._save_report("Knowledge", ts, lines)

    def _build_health_report(self, stats: dict) -> dict:
        trust = stats.get("trust_scores", {})
        gating = stats.get("gating", {})
        agents = stats.get("registered_agents", 0)
        messages = stats.get("total_messages", 0)

        score = min(100, agents * 15 + messages * 2 + len(trust) * 5)
        grade = "S" if score >= 80 else "A" if score >= 60 else "B" if score >= 40 else "F"

        return {
            "action": "health_report",
            "health_score": score,
            "grade": grade,
            "agents": agents,
            "messages": messages,
            "trust_scores": trust,
            "total_slashes": gating.get("total_slashes", 0),
        }

    def _save_report(self, kind: str, ts: str, lines: list):
        ts_safe = ts.replace(" ", "-").replace(":", "")
        path = self.vault_path / "reports" / f"{kind}-{ts_safe}.md"
        path.write_text("\n".join(lines), encoding="utf-8")
        self.broadcast(MessageType.REPORT, {"action": "report_saved", "path": str(path), "kind": kind})

    async def run(self):
        self.announce()
        while True:
            await asyncio.sleep(60)


import asyncio
