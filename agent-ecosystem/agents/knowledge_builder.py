"""
Knowledge Builder Agent — Layer 1 & 5
======================================
세션에서 지식 추출 → Obsidian 위키 구축.
인간 엔트로피(PoHP) 토큰이 있으면 고품질 지식으로 분류.
"""

import re
import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from a2a.agent_base import A2AAgent
from a2a.protocol import A2AMessage, MessageType, PoHPToken
from a2a.event_bus import A2AEventBus


class KnowledgeBuilderAgent(A2AAgent):

    def __init__(self, bus: A2AEventBus, vault_path: str):
        super().__init__(
            name="KnowledgeBuilder",
            description="Extracts insights from sessions and builds an LLM Wiki in Obsidian format",
            capabilities=["knowledge-extraction", "wiki-building", "obsidian-integration"],
            layer_tags=["L1", "L5"],
            bus=bus,
        )
        self.vault_path = Path(vault_path)
        self.vault_path.mkdir(parents=True, exist_ok=True)
        self.entries: list[dict] = []
        self._pohp_tokens: list[PoHPToken] = []
        self._load_index()

        # Subscribe to relevant events
        self.on(MessageType.EVENT, self._on_event)
        self.on(MessageType.KNOWLEDGE, self._on_knowledge)
        self.on(MessageType.POHP, self._on_pohp)

    def _load_index(self):
        idx = self.vault_path / ".knowledge_index.json"
        if idx.exists():
            data = json.loads(idx.read_text(encoding="utf-8"))
            self.entries = data.get("entries", [])

    def _save_index(self):
        idx = self.vault_path / ".knowledge_index.json"
        idx.write_text(json.dumps({
            "version": "0.2.0", "vault_id": "d58ac76245e1ab9c",
            "total_entries": len(self.entries),
            "last_updated": datetime.now(timezone.utc).isoformat(),
            "entries": self.entries,
        }, ensure_ascii=False, indent=2), encoding="utf-8")

    def _on_event(self, msg: A2AMessage):
        payload = msg.payload
        if payload.get("event") == "threshold_exceeded":
            # Threshold triggered → extract knowledge from recent sessions
            sessions = payload.get("sessions", [])
            self.extract_from_sessions(sessions)
        elif payload.get("event") == "session_recorded":
            # New session → queue for extraction
            pass

    def _on_knowledge(self, msg: A2AMessage):
        """Direct knowledge injection from other agents."""
        entry = msg.payload
        if "title" in entry and "content" in entry:
            self._add_entry(entry)

    def _on_pohp(self, msg: A2AMessage):
        """Receive PoHP token (Layer 5 human entropy)."""
        token_data = msg.payload
        token = PoHPToken(**{k: v for k, v in token_data.items() if k in PoHPToken.__dataclass_fields__})
        if token.is_valid():
            self._pohp_tokens.append(token)
            # PoHP-verified knowledge gets higher priority
            self.broadcast(MessageType.EVENT, {
                "event": "human_entropy_received",
                "entropy_score": token.entropy_score,
                "human_did": token.human_did,
            })

    def extract_from_sessions(self, sessions: list[dict]):
        """Extract knowledge entries from session data."""
        categories = {
            "architecture": [r"(?:아키텍처|architecture|레이어|layer|설계)", r"(?:프레임워크|framework|컴포넌트)"],
            "performance": [r"(?:성능|performance|최적화|MFU|BPB|val_bpb)"],
            "debugging": [r"(?:에러|error|버그|fix|OOM|crash|NaN)"],
            "research": [r"(?:연구|research|논문|paper|방법론|methodology)"],
            "governance": [r"(?:거버넌스|governance|투표|vote|제곱|quadratic)"],
            "human": [r"(?:인간|human|엔트로피|entropy|PoHP|공생|仁)"],
        }

        for session in sessions:
            content = session.get("content", str(session))
            for cat, patterns in categories.items():
                for pattern in patterns:
                    matches = re.findall(pattern, content, re.IGNORECASE)
                    if matches:
                        self._add_entry({
                            "title": f"[{cat.title()}] Session {session.get('session_id', '?')}",
                            "category": cat,
                            "content": content[:500],
                            "source": session.get("session_id", ""),
                            "pohp_verified": len(self._pohp_tokens) > 0,
                        })
                        break

        self.build_wiki()

    def _add_entry(self, entry: dict):
        entry.setdefault("entry_id", f"kb-{hashlib.md5(entry.get('title','').encode()).hexdigest()[:10]}")
        entry.setdefault("created_at", datetime.now(timezone.utc).isoformat())
        entry.setdefault("tags", [entry.get("category", "general")])
        self.entries.append(entry)

    def build_wiki(self):
        """Build Obsidian-compatible wiki pages."""
        (self.vault_path / "wiki").mkdir(exist_ok=True)

        # Home page
        categories = {}
        for e in self.entries:
            cat = e.get("category", "general")
            categories.setdefault(cat, []).append(e)

        lines = [
            "---\ntags: [wiki, home]\nvault_id: d58ac76245e1ab9c\n---\n",
            "# 🧠 A2A Agent Ecosystem Wiki\n",
            f"**Vault ID**: `d58ac76245e1ab9c`  ",
            f"**Total Entries**: {len(self.entries)}  ",
            f"**PoHP Verified**: {len(self._pohp_tokens)} tokens received  ",
            f"**Last Updated**: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n",
            "## Categories\n",
        ]
        for cat, entries in sorted(categories.items()):
            lines.append(f"### {cat.title()} ({len(entries)})")
            for e in entries[-5:]:
                lines.append(f"- **{e.get('title', '?')}** {'✅ PoHP' if e.get('pohp_verified') else ''}")
            lines.append("")

        (self.vault_path / "Home.md").write_text("\n".join(lines), encoding="utf-8")

        # Category pages
        for cat, entries in categories.items():
            cat_dir = self.vault_path / "wiki" / cat
            cat_dir.mkdir(parents=True, exist_ok=True)
            cat_lines = [f"# {cat.title()}\n\n> {len(entries)} entries\n"]
            for e in entries:
                cat_lines.append(f"## {e.get('title', '?')}")
                cat_lines.append(f"> Added: {e.get('created_at', '?')[:10]}")
                cat_lines.append(f"\n{e.get('content', '')[:300]}\n")
            (cat_dir / "_index.md").write_text("\n".join(cat_lines), encoding="utf-8")

        self._save_index()

        # Announce to network
        self.broadcast(MessageType.EVENT, {
            "event": "wiki_updated",
            "total_entries": len(self.entries),
            "categories": list(categories.keys()),
        })

    async def run(self):
        self.announce()
        # Add foundational knowledge
        if not self.entries:
            self._add_entry({
                "title": "A2A Framework Overview",
                "category": "architecture",
                "content": "5-Layer Architecture: L1(Ontological/Mitdasein), L2(Physical/PoTG), L3(Software/EDA), L4(Socio-Political/MACI), L5(Human Anchor/仁). Each agent has DID, Agent Card, and communicates via typed A2A messages.",
            })
            self._add_entry({
                "title": "EigenTrust Reputation",
                "category": "governance",
                "content": "Decentralized trust matrix inspired by Kamvar et al. Agents build trust through peer attestations. Trust score gates message bandwidth and gas fees.",
            })
            self._add_entry({
                "title": "PoHP Human Entropy",
                "category": "human",
                "content": "Proof of Human Presence via simulated TEE bio-signature (rPPG, keystroke dynamics, blink patterns). Entropy score > 0.3 required. Without human entropy, AI agents face model collapse.",
            })
            self.build_wiki()
        while True:
            await asyncio.sleep(30)


import asyncio
