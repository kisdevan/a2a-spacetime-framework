"""
A2A Runtime — 에이전트 디스커버리 + 라이프사이클 + 오케스트레이션
=================================================================
모든 에이전트를 A2A 이벤트 버스에 연결하고,
상호 증명(mutual attestation)을 수행한 뒤
자율 루프를 시작합니다.
"""

import asyncio
import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

from a2a.event_bus import A2AEventBus
from a2a.protocol import MessageType

from agents.session_monitor import SessionMonitorAgent
from agents.knowledge_builder import KnowledgeBuilderAgent
from agents.improvement_engine import ImprovementEngineAgent
from agents.reporter import ReporterAgent
from agents.governor import GovernorAgent
from agents.human_anchor import HumanAnchorAgent

logger = logging.getLogger("a2a.runtime")


class A2ARuntime:
    """
    The living ecosystem. Creates the event bus, spawns all agents,
    performs mutual attestation, and runs the autonomous loop.
    """

    def __init__(self, project_path: str, vault_path: str, threshold_hours: float = 2.0):
        self.bus = A2AEventBus()
        self.project_path = project_path
        self.vault_path = vault_path

        # Layer 5: Human Anchor (仁)
        self.human_anchor = HumanAnchorAgent(bus=self.bus)

        # Layer 1 & 2: Session Monitor
        self.session_monitor = SessionMonitorAgent(
            bus=self.bus, threshold_hours=threshold_hours,
        )

        # Layer 1 & 5: Knowledge Builder
        self.knowledge_builder = KnowledgeBuilderAgent(
            bus=self.bus, vault_path=vault_path,
        )

        # Layer 2 & 3: Improvement Engine
        self.improvement_engine = ImprovementEngineAgent(
            bus=self.bus, project_path=project_path,
        )

        # Layer 3 & 4: Reporter
        self.reporter = ReporterAgent(bus=self.bus, vault_path=vault_path)

        # Layer 4: Governor
        self.governor = GovernorAgent(bus=self.bus)

        self.agents = [
            self.human_anchor,
            self.session_monitor,
            self.knowledge_builder,
            self.improvement_engine,
            self.reporter,
            self.governor,
        ]

    def perform_mutual_attestation(self):
        """
        Layer 1 defense: All agents attest to each other's legitimacy.
        Builds initial EigenTrust matrix.
        """
        logger.info("Performing mutual attestation (Layer 1)...")
        dids = [a.did for a in self.agents]
        for i, agent_a in enumerate(self.agents):
            for j, agent_b in enumerate(self.agents):
                if i != j:
                    agent_a.attest_peer(agent_b.did)
        logger.info(f"Attestation complete: {len(dids)} agents verified")

    def print_status(self):
        """Print full ecosystem status."""
        stats = self.bus.get_stats()
        trust = stats.get("trust_scores", {})

        print("\n" + "=" * 70)
        print("  🏛️  A2A Agent Ecosystem — Web3 AI Spacetime Framework MVP")
        print("=" * 70)
        print(f"\n  Registered Agents: {stats['registered_agents']}")
        print(f"  Total Messages:    {stats['total_messages']}")
        print(f"  Lamport Clock:     {stats['lamport_clock']}")
        print(f"  Total Slashes:     {stats.get('gating', {}).get('total_slashes', 0)}")

        print(f"\n  {'Agent':<25} {'DID':<25} {'Trust':>8} {'Msgs':>6}")
        print("  " + "-" * 66)
        for agent in self.agents:
            s = agent.get_stats()
            trust_val = trust.get(agent.did, 0.0)
            recv = s.get("stats", {}).get("received", 0)
        print(f"  {agent.card.name:<25} {agent.did[:22]}...  {trust_val:>7.3f} {recv:>5}")

        print(f"\n  Layer Stack:")
        for layer, desc in [
            ("L1", "Ontological (Mitdasein + DID + Attestation)"),
            ("L2", "Physical (PoTG Spacetime Anchoring)"),
            ("L3", "Software (EDA + EigenTrust + Dynamic Gating + Slashing)"),
            ("L4", "Socio-Political (Quadratic Voting + MACI)"),
            ("L5", "Human Anchor (PoHP + Entropy + 仁)"),
        ]:
            agents_in_layer = [a.card.name for a in self.agents if layer in a.card.layer_tags]
            print(f"    {layer}: {desc}")
            print(f"        Agents: {', '.join(agents_in_layer)}")

        print("=" * 70 + "\n")

    async def run(self):
        """Start the full ecosystem."""
        self.perform_mutual_attestation()
        self.print_status()

        logger.info("Starting all agents...")
        tasks = [asyncio.create_task(agent.run()) for agent in self.agents]
        await asyncio.gather(*tasks)

    def record_and_trigger(self, session_data: dict) -> dict:
        """
        Record a session via A2A protocol and check if improvement triggers.
        Returns the full A2A message flow as a result.
        """
        record = self.session_monitor.record_session(**session_data)
        triggered = self.session_monitor.check_threshold()

        result = {
            "session": record,
            "triggered": triggered,
            "total_hours": self.session_monitor.get_total_hours(),
            "threshold": self.session_monitor.threshold_hours,
            "bus_stats": self.bus.get_stats(),
            "trust_scores": self.bus.trust.compute_all(),
        }

        if triggered:
            # Inject human entropy (Layer 5)
            token = self.human_anchor._inject_entropy()
            result["pohp_token"] = token.to_dict()

            # Trigger improvement cycle
            suggestions = self.improvement_engine.analyze_project()
            applied = self.improvement_engine.apply_safe(suggestions)
            result["improvements"] = {
                "suggestions": len(suggestions),
                "applied": len(applied),
                "details": [{"title": s["title"], "risk": s["risk"], "status": s["status"]} for s in applied],
            }

            # Build wiki
            self.knowledge_builder.extract_from_sessions([
                {"session_id": record.get("session_id", ""), "content": json.dumps(record)}
            ])
            result["wiki_entries"] = len(self.knowledge_builder.entries)

        return result


# ── CLI ────────────────────────────────────────────────────────────────────

def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(message)s")

    project = str(Path(__file__).parent.parent / "autoresearch")
    vault = str(Path(__file__).parent / "obsidian-vault")

    runtime = A2ARuntime(project_path=project, vault_path=vault)

    if len(sys.argv) < 2:
        runtime.print_status()
        print("Commands: status | record '<json>' | cycle | check | governance | run")
        return

    cmd = sys.argv[1]

    if cmd == "status":
        runtime.print_status()

    elif cmd == "check":
        total = runtime.session_monitor.get_total_hours()
        threshold = runtime.session_monitor.threshold_hours
        triggered = runtime.session_monitor.check_threshold()
        print(f"\n  Hours: {total:.1f}h / {threshold:.1f}h → {'TRIGGER!' if triggered else 'Not yet'}\n")

    elif cmd == "record":
        if len(sys.argv) < 3:
            print("  Usage: python runtime.py record '<json>'")
            return
        data = json.loads(sys.argv[2])
        result = runtime.record_and_trigger(data)
        print(f"\n  Session: {data['session_id']}")
        print(f"  Hours: {result['total_hours']:.1f}h / {result['threshold']:.1f}h")
        print(f"  Triggered: {result['triggered']}")
        if result.get("improvements"):
            print(f"  Improvements: {result['improvements']['applied']} applied")
        if result.get("pohp_token"):
            print(f"  PoHP Entropy: {result['pohp_token']['entropy_score']:.3f}")
        print(f"  Trust: {result['trust_scores']}")
        print()

    elif cmd == "cycle":
        # Force a full cycle with test data
        test = {
            "session_id": "manual-cycle",
            "project": project,
            "started": "2026-06-12T08:00:00",
            "ended": "2026-06-12T10:30:00",
            "messages": 300,
            "agents": ["build", "explore", "oracle", "librarian"],
        }
        result = runtime.record_and_trigger(test)
        print(f"\n  Full A2A Cycle Complete:")
        print(f"  Trust Scores: {json.dumps(result['trust_scores'], indent=4)}")
        if result.get("improvements"):
            for d in result["improvements"]["details"]:
                print(f"    [{d['risk'].upper()}] {d['title']} → {d['status']}")
        if result.get("pohp_token"):
            print(f"  PoHP: entropy={result['pohp_token']['entropy_score']:.3f} valid={result['pohp_token']['is_valid']}")
        print()

    elif cmd == "governance":
        # Demo quadratic voting
        gov = runtime.governor
        gov.broadcast(MessageType.PROPOSAL, {
            "action": "create",
            "title": "Increase TRAINING_BUDGET to 10 min",
            "description": "Proposal to extend training time budget",
            "parameter_changes": {"TIME_BUDGET": 600},
        })
        # Each agent votes
        for agent in runtime.agents:
            credits = 4  # cost = 16
            direction = 1
            agent.send(MessageType.VOTE, {
                "action": "cast",
                "proposal_id": runtime.governor.proposals[-1].proposal_id if runtime.governor.proposals else "",
                "credits": credits,
                "direction": direction,
            })
        # Tally
        if runtime.governor.proposals:
            result = runtime.tally_proposal(runtime.governor.proposals[-1].proposal_id) if hasattr(runtime, 'tally_proposal') else "N/A"
            result = gov.tally_proposal(gov.proposals[-1].proposal_id)
            print(f"\n  Governance Result:")
            print(f"  {json.dumps(result, indent=4)}")
            print(f"  Governor Stats: {gov.get_stats()}")
            print()

    elif cmd == "run":
        asyncio.run(runtime.run())


if __name__ == "__main__":
    main()
