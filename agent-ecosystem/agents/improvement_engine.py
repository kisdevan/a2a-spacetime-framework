"""
Improvement Engine Agent — Layer 2 & 3
=======================================
프로젝트 코드 분석 → 개선 제안 → 안전한 것만 자동 적용.
PoTG (Proof of Token Generation)로 연산 무결성 시뮬레이션.
슬래싱 메커니즘으로 악성 개선 방지.
"""

import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from enum import Enum

from a2a.agent_base import A2AAgent
from a2a.protocol import A2AMessage, MessageType, SpacetimeAnchor
from a2a.event_bus import A2AEventBus


class Risk(str, Enum):
    SAFE = "safe"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ImprovementEngineAgent(A2AAgent):

    def __init__(self, bus: A2AEventBus, project_path: str):
        super().__init__(
            name="ImprovementEngine",
            description="Analyzes project code and suggests/applies improvements with PoTG integrity",
            capabilities=["code-analysis", "improvement-suggestion", "potg-verification", "safe-apply"],
            layer_tags=["L2", "L3"],
            bus=bus,
        )
        self.project_path = Path(project_path)
        self.improvements: list[dict] = []
        self._log_file = Path(__file__).parent.parent / "improvements_a2a.jsonl"
        self.on(MessageType.EVENT, self._on_event)
        self.on(MessageType.IMPROVEMENT, self._on_improvement)

    def _on_event(self, msg: A2AMessage):
        if msg.payload.get("event") == "threshold_exceeded":
            suggestions = self.analyze_project()
            applied = self.apply_safe(suggestions)
            # Broadcast results
            self.broadcast(MessageType.IMPROVEMENT, {
                "action": "cycle_complete",
                "suggestions": len(suggestions),
                "applied": len(applied),
                "details": [{"title": s["title"], "risk": s["risk"]} for s in applied],
            })

    def _on_improvement(self, msg: A2AMessage):
        """Handle improvement requests from other agents."""
        if msg.payload.get("action") == "suggest":
            suggestions = self.analyze_project()
            self.send(MessageType.RESPONSE, {
                "suggestions": suggestions,
            }, recipient=msg.sender_did)

    def analyze_project(self) -> list[dict]:
        """Analyze project and generate PoTG-anchored improvement suggestions."""
        suggestions = []
        spacetime = SpacetimeAnchor(agent_did=self.did)

        # Analyze train.py
        train_py = self.project_path / "train.py"
        if train_py.exists():
            content = train_py.read_text(encoding="utf-8")
            # PoTG: checksum of analyzed content
            content_hash = hashlib.sha256(content.encode()).hexdigest()[:16]

            if "WARMDOWN_RATIO" in content:
                for line in content.split("\n"):
                    if "WARMDOWN_RATIO" in line and "=" in line:
                        try:
                            val = float(line.split("=")[1].strip().split("#")[0].strip())
                            suggestions.append({
                                "title": f"Warmdown Ratio = {val}",
                                "description": "LR schedule warmdown. Consider experimenting with different ratios.",
                                "risk": Risk.LOW.value, "target": "train.py",
                                "type": "configuration",
                                "potg_checksum": content_hash,
                                "spacetime_seq": spacetime.sequence,
                            })
                        except (ValueError, IndexError):
                            pass

            if "WEIGHT_DECAY" in content:
                suggestions.append({
                    "title": "Weight Decay Interaction",
                    "description": "Weight decay interacts with Muon optimizer. Verify alignment with model depth.",
                    "risk": Risk.MEDIUM.value, "target": "train.py",
                    "type": "configuration", "potg_checksum": content_hash,
                })

            if "gc.disable()" in content:
                suggestions.append({
                    "title": "GC Freeze Pattern",
                    "description": "GC is disabled after step 0 with periodic re-enable at 5000 steps. Review timing.",
                    "risk": Risk.LOW.value, "target": "train.py",
                    "type": "performance", "potg_checksum": content_hash,
                })

        # Analyze prepare.py (read-only suggestions)
        prepare_py = self.project_path / "prepare.py"
        if prepare_py.exists():
            suggestions.append({
                "title": "MAX_SEQ_LEN = 2048",
                "description": "Fixed sequence length. Longer = better language modeling but quadratic memory.",
                "risk": Risk.SAFE.value, "target": "prepare.py",
                "type": "documentation",
                "potg_checksum": hashlib.sha256(prepare_py.read_bytes()).hexdigest()[:16],
            })

        # Check results.tsv
        results_tsv = self.project_path / "results.tsv"
        if not results_tsv.exists():
            suggestions.append({
                "title": "Create results.tsv",
                "description": "Initialize experiment tracking log.",
                "risk": Risk.SAFE.value, "target": "results.tsv",
                "type": "documentation", "potg_checksum": "",
                "auto_content": "commit\tval_bpb\tmemory_gb\tstatus\tdescription\n",
            })

        # Check .gitignore
        gitignore = self.project_path / ".gitignore"
        if gitignore.exists() and "results.tsv" not in gitignore.read_text(encoding="utf-8"):
            suggestions.append({
                "title": "Add results.tsv to .gitignore",
                "description": "Results TSV should remain untracked per autoresearch methodology.",
                "risk": Risk.SAFE.value, "target": ".gitignore", "type": "pattern",
                "potg_checksum": "",
            })

        # Analyze program.md
        program_md = self.project_path / "program.md"
        if program_md.exists() and "simplicity" not in program_md.read_text(encoding="utf-8").lower():
            suggestions.append({
                "title": "Add Simplicity Criterion",
                "description": "Program instructions should include the simplicity criterion.",
                "risk": Risk.SAFE.value, "target": "program.md", "type": "documentation",
                "potg_checksum": "",
            })

        for s in suggestions:
            s["suggested_by"] = self.did
            s["suggested_at"] = datetime.now(timezone.utc).isoformat()
        return suggestions

    def apply_safe(self, suggestions: list[dict]) -> list[dict]:
        """Apply only SAFE and LOW risk improvements. Log all to JSONL."""
        applied = []
        for s in suggestions:
            risk = s.get("risk", "high")
            if risk in (Risk.SAFE.value, Risk.LOW.value):
                target = self.project_path / s["target"]
                try:
                    auto_content = s.get("auto_content")
                    if auto_content and risk == Risk.SAFE.value:
                        target.parent.mkdir(parents=True, exist_ok=True)
                        if not target.exists():
                            target.write_text(auto_content, encoding="utf-8")
                            s["status"] = "applied"
                        else:
                            s["status"] = "skipped_exists"
                    else:
                        s["status"] = "documented"
                    applied.append(s)
                except Exception as e:
                    s["status"] = f"failed: {e}"
                    # Report to network (potential slashing trigger if malicious)
            else:
                s["status"] = "discarded"

            self.improvements.append(s)
            self._log(s)

        # Attest that analysis was done honestly
        for a in applied:
            self.attest_peer(self.did)  # Self-attest (in production: peer would verify PoTG)
        return applied

    def _log(self, improvement: dict):
        with open(self._log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(improvement, ensure_ascii=False) + "\n")

    async def run(self):
        self.announce()
        while True:
            await asyncio.sleep(120)


import asyncio
