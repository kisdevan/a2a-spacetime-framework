"""
Agent Ecosystem for Autoresearch
=================================
A self-improving agent ecosystem that monitors OpenCode sessions,
builds an LLM Wiki in Obsidian, and autonomously improves the project.

Architecture:
- SessionMonitor: Tracks session usage time (2hr threshold)
- KnowledgeBuilder: Extracts insights → Obsidian markdown wiki
- ImprovementEngine: Analyzes and improves project/agents
- Reporter: Generates improvement reports
- Orchestrator: Coordinates all agents in an autonomous loop
"""

__version__ = "0.1.0"
