"""
Knowledge Builder Agent
======================
Extracts insights from OpenCode sessions and builds an LLM Wiki
stored as Obsidian-compatible markdown files.

Knowledge Categories:
- architecture: System architecture decisions
- patterns: Code patterns and conventions discovered
- performance: Performance optimization insights
- debugging: Debugging techniques and solutions
- research: Research findings and methodology
- methodology: Autoresearch methodology insights
"""

import json
import re
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, field

from config import ObsidianConfig, KnowledgeBuilderConfig, EcosystemConfig


@dataclass
class KnowledgeEntry:
    """A single knowledge entry for the wiki."""
    title: str
    category: str
    content: str
    source_session: str
    tags: list = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    entry_id: str = ""
    
    def __post_init__(self):
        if not self.entry_id:
            content_hash = hashlib.md5(
                f"{self.title}:{self.content[:100]}".encode()
            ).hexdigest()[:12]
            self.entry_id = f"kb-{content_hash}"


@dataclass
class WikiPage:
    """An Obsidian-compatible wiki page."""
    title: str
    path: str          # Relative path within vault
    content: str       # Markdown content
    frontmatter: dict = field(default_factory=dict)
    tags: list = field(default_factory=list)
    links: list = field(default_factory=list)  # [[wikilinks]]


class KnowledgeBuilder:
    """
    Builds and maintains an LLM Wiki in Obsidian format.
    
    Usage:
        builder = KnowledgeBuilder(obsidian_config, knowledge_config)
        builder.extract_from_session(session_messages)
        builder.build_wiki_pages()
        builder.save_to_vault()
    """

    def __init__(self, obsidian_config: ObsidianConfig, knowledge_config: KnowledgeBuilderConfig):
        self.obsidian_config = obsidian_config
        self.knowledge_config = knowledge_config
        self.vault_path = Path(obsidian_config.vault_path)
        self.entries: list[KnowledgeEntry] = []
        self.pages: list[WikiPage] = []
        self._load_existing_entries()

    def _load_existing_entries(self):
        """Load existing knowledge entries from the vault."""
        index_file = self.vault_path / ".knowledge_index.json"
        if index_file.exists():
            with open(index_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            for entry_data in data.get("entries", []):
                # Index stores summaries; reconstruct with placeholder content
                if "content" not in entry_data:
                    entry_data["content"] = f"(Loaded from index: {entry_data.get('title', 'unknown')})"
                self.entries.append(KnowledgeEntry(**entry_data))

    def _save_index(self):
        """Save the knowledge entry index."""
        index_file = self.vault_path / ".knowledge_index.json"
        data = {
            "version": "0.1.0",
            "vault_id": self.obsidian_config.vault_id,
            "last_updated": datetime.now().isoformat(),
            "total_entries": len(self.entries),
            "entries": [
                {
                    "entry_id": e.entry_id,
                    "title": e.title,
                    "category": e.category,
                    "source_session": e.source_session,
                    "tags": e.tags,
                    "created_at": e.created_at,
                }
                for e in self.entries
            ]
        }
        with open(index_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def extract_from_session(self, session_messages: list[dict], session_id: str = "") -> list[KnowledgeEntry]:
        """
        Extract knowledge entries from session messages.
        
        Args:
            session_messages: List of message dicts with 'role' and 'content'
            session_id: Source session identifier
        Returns:
            List of extracted KnowledgeEntry objects
        """
        new_entries = []
        
        for msg in session_messages:
            content = msg.get("content", "")
            role = msg.get("role", "")
            
            if role != "assistant" or len(content) < self.knowledge_config.min_insight_length:
                continue
            
            # Pattern-based extraction
            entries = self._extract_patterns(content, session_id)
            new_entries.extend(entries)
        
        # Deduplicate
        existing_ids = {e.entry_id for e in self.entries}
        for entry in new_entries:
            if entry.entry_id not in existing_ids:
                self.entries.append(entry)
                existing_ids.add(entry.entry_id)
        
        return new_entries

    def _extract_patterns(self, content: str, session_id: str) -> list[KnowledgeEntry]:
        """Extract knowledge entries using pattern matching."""
        entries = []
        
        # Pattern 1: Architecture decisions
        arch_patterns = [
            r"(?:아키텍처|architecture|설계|design)[^\n]*?([^\n]{20,})",
            r"(?:레이어|layer|컴포넌트|component)[^\n]*?([^\n]{20,})",
        ]
        for pattern in arch_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                entries.append(KnowledgeEntry(
                    title=f"Architecture: {match[:50]}",
                    category="architecture",
                    content=match.strip(),
                    source_session=session_id,
                    tags=["architecture", "design"],
                ))
        
        # Pattern 2: Performance insights
        perf_patterns = [
            r"(?:성능|performance|최적화|optimization|MFU|BPB|val_bpb)[^\n]*?([^\n]{20,})",
            r"(?:VRAM|메모리|memory|속도|speed|throughput)[^\n]*?([^\n]{20,})",
        ]
        for pattern in perf_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                entries.append(KnowledgeEntry(
                    title=f"Performance: {match[:50]}",
                    category="performance",
                    content=match.strip(),
                    source_session=session_id,
                    tags=["performance", "optimization"],
                ))
        
        # Pattern 3: Debugging techniques
        debug_patterns = [
            r"(?:에러|error|버그|bug|수정|fix|해결|resolve)[^\n]*?([^\n]{20,})",
            r"(?:OOM|crash|NaN|실패|fail)[^\n]*?([^\n]{20,})",
        ]
        for pattern in debug_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                entries.append(KnowledgeEntry(
                    title=f"Debugging: {match[:50]}",
                    category="debugging",
                    content=match.strip(),
                    source_session=session_id,
                    tags=["debugging", "fix"],
                ))
        
        # Pattern 4: Research findings
        research_patterns = [
            r"(?:연구|research|논문|paper|프레임워크|framework)[^\n]*?([^\n]{20,})",
            r"(?:방법론|methodology|실험|experiment)[^\n]*?([^\n]{20,})",
        ]
        for pattern in research_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                entries.append(KnowledgeEntry(
                    title=f"Research: {match[:50]}",
                    category="research",
                    content=match.strip(),
                    source_session=session_id,
                    tags=["research", "methodology"],
                ))
        
        return entries

    def extract_from_text(self, text: str, title: str, category: str, session_id: str = "manual") -> KnowledgeEntry:
        """Manually add a knowledge entry from text."""
        entry = KnowledgeEntry(
            title=title,
            category=category,
            content=text,
            source_session=session_id,
            tags=[category],
        )
        existing_ids = {e.entry_id for e in self.entries}
        if entry.entry_id not in existing_ids:
            self.entries.append(entry)
        return entry

    def build_wiki_pages(self) -> list[WikiPage]:
        """Build Obsidian-compatible wiki pages from knowledge entries."""
        self.pages = []
        
        # Group entries by category
        categories: dict[str, list[KnowledgeEntry]] = {}
        for entry in self.entries:
            categories.setdefault(entry.category, []).append(entry)
        
        # Create category index pages
        for cat, cat_entries in categories.items():
            page = self._build_category_page(cat, cat_entries)
            self.pages.append(page)
        
        # Create individual entry pages
        for entry in self.entries:
            page = self._build_entry_page(entry)
            self.pages.append(page)
        
        # Create master index page
        self.pages.append(self._build_master_index())
        
        # Create Agent Ecosystem documentation page
        self.pages.append(self._build_ecosystem_doc())
        
        return self.pages

    def _build_category_page(self, category: str, entries: list[KnowledgeEntry]) -> WikiPage:
        """Build a category index page."""
        lines = [
            f"---",
            f"tags: [wiki, {category}, index]",
            f"created: {datetime.now().strftime('%Y-%m-%d')}",
            f"vault_id: {self.obsidian_config.vault_id}",
            f"---",
            f"",
            f"# {category.title()}",
            f"",
            f"> [!info] Knowledge Category",
            f"> {len(entries)} entries in this category",
            f"",
        ]
        
        for entry in sorted(entries, key=lambda e: e.created_at, reverse=True):
            lines.append(f"## [[{self._safe_filename(entry.title)}]]")
            lines.append(f"> Added: {entry.created_at[:10]} | Session: `{entry.source_session}`")
            lines.append(f"")
            # Truncated preview
            preview = entry.content[:200] + "..." if len(entry.content) > 200 else entry.content
            lines.append(preview)
            lines.append(f"")
            if entry.tags:
                lines.append(f"Tags: {' '.join(f'#{t}' for t in entry.tags)}")
                lines.append(f"")
        
        lines.append(f"---")
        lines.append(f"*Auto-generated by Agent Ecosystem Knowledge Builder*")
        
        return WikiPage(
            title=f"{category.title()} Index",
            path=f"{self.obsidian_config.wiki_dir}/{category}/_index.md",
            content="\n".join(lines),
            tags=["wiki", category, "index"],
            links=[self._safe_filename(e.title) for e in entries],
        )

    def _build_entry_page(self, entry: KnowledgeEntry) -> WikiPage:
        """Build an individual entry page."""
        safe_name = self._safe_filename(entry.title)
        category_dir = f"{self.obsidian_config.wiki_dir}/{entry.category}"
        
        lines = [
            f"---",
            f"entry_id: {entry.entry_id}",
            f"category: {entry.category}",
            f"source_session: \"{entry.source_session}\"",
            f"created: {entry.created_at[:10]}",
            f"tags: [wiki, {entry.category}, {', '.join(entry.tags)}]",
            f"vault_id: {self.obsidian_config.vault_id}",
            f"---",
            f"",
            f"# {entry.title}",
            f"",
            f"**Category**: [[{entry.category.title()}]]",
            f"**Session**: `{entry.source_session}`",
            f"**Added**: {entry.created_at[:10]}",
            f"",
            f"---",
            f"",
            entry.content,
            f"",
            f"---",
            f"Tags: {' '.join(f'#{t}' for t in entry.tags)}",
        ]
        
        return WikiPage(
            title=entry.title,
            path=f"{category_dir}/{safe_name}.md",
            content="\n".join(lines),
            tags=entry.tags,
        )

    def _build_master_index(self) -> WikiPage:
        """Build the master wiki index page (Home)."""
        categories = {}
        for entry in self.entries:
            categories.setdefault(entry.category, []).append(entry)
        
        lines = [
            f"---",
            f"tags: [wiki, home, index]",
            f"vault_id: {self.obsidian_config.vault_id}",
            f"---",
            f"",
            f"# 🧠 Agent Ecosystem LLM Wiki",
            f"",
            f"> [!quote] Autoresearch Knowledge Base",
            f"> Living documentation built from session insights",
            f"",
            f"**Vault ID**: `{self.obsidian_config.vault_id}`",
            f"**Total Entries**: {len(self.entries)}",
            f"**Last Updated**: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            f"",
            f"## Categories",
            f"",
        ]
        
        for cat, cat_entries in sorted(categories.items()):
            lines.append(f"### [[{cat.title()}]] ({len(cat_entries)} entries)")
            for entry in cat_entries[:5]:
                lines.append(f"- [[{self._safe_filename(entry.title)}]]")
            if len(cat_entries) > 5:
                lines.append(f"- *...and {len(cat_entries) - 5} more*")
            lines.append("")
        
        lines.extend([
            f"## Quick Links",
            f"",
            f"- [[Agent Ecosystem]] - System overview",
            f"- [[Recent Improvements]] - Latest improvement log",
            f"- [[Session History]] - Tracked sessions",
            f"",
            f"---",
            f"*Auto-maintained by the Knowledge Builder Agent*",
        ])
        
        return WikiPage(
            title="Home",
            path="Home.md",
            content="\n".join(lines),
            tags=["wiki", "home", "index"],
            links=[cat.title() for cat in categories.values() for cat in []],
        )

    def _build_ecosystem_doc(self) -> WikiPage:
        """Build the Agent Ecosystem documentation page."""
        lines = [
            f"---",
            f"tags: [wiki, ecosystem, documentation]",
            f"vault_id: {self.obsidian_config.vault_id}",
            f"---",
            f"",
            f"# 🤖 Agent Ecosystem",
            f"",
            f"The self-improving agent ecosystem that monitors sessions, builds knowledge, and autonomously improves the project.",
            f"",
            f"## Agents",
            f"",
            f"| Agent | Role | Trigger |",
            f"|-------|------|---------|",
            f"| [[Session Monitor]] | Track session time | Every 5 min |",
            f"| [[Knowledge Builder]] | Extract insights → Wiki | On trigger |",
            f"| [[Improvement Engine]] | Analyze & improve code | On trigger |",
            f"| [[Reporter]] | Generate reports | On trigger |",
            f"| [[Orchestrator]] | Coordinate all agents | Continuous |",
            f"",
            f"## Workflow",
            f"",
            f"```mermaid",
            f"graph TD",
            f"    A[Session Monitor] -->|2h threshold| B[Orchestrator]",
            f"    B --> C[Knowledge Builder]",
            f"    B --> D[Improvement Engine]",
            f"    C --> E[Obsidian Wiki]",
            f"    D --> F[Code Changes]",
            f"    B --> G[Reporter]",
            f"    G --> E",
            f"```",
            f"",
            f"## Configuration",
            f"",
            f"- **Session Threshold**: 2 hours",
            f"- **Cooldown**: 4 hours",
            f"- **Vault ID**: `{self.obsidian_config.vault_id}`",
            f"- **Check Interval**: 5 minutes",
            f"",
            f"---",
            f"*Part of the Autoresearch Agent Ecosystem*",
        ]
        
        return WikiPage(
            title="Agent Ecosystem",
            path=f"{self.obsidian_config.wiki_dir}/Agent Ecosystem.md",
            content="\n".join(lines),
            tags=["wiki", "ecosystem", "documentation"],
        )

    def save_to_vault(self) -> list[Path]:
        """Save all wiki pages to the Obsidian vault."""
        saved_files = []
        
        for page in self.pages:
            file_path = self.vault_path / page.path
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(page.content)
            
            saved_files.append(file_path)
        
        self._save_index()
        return saved_files

    @staticmethod
    def _safe_filename(title: str) -> str:
        """Convert a title to a safe Obsidian filename."""
        # Remove special characters, keep alphanumeric, spaces, hyphens
        safe = re.sub(r'[<>:"/\\|?*#]', '', title)
        safe = safe.strip()[:100]
        return safe if safe else "untitled"

    def get_stats(self) -> dict:
        """Get knowledge base statistics."""
        categories = {}
        for entry in self.entries:
            categories[entry.category] = categories.get(entry.category, 0) + 1
        
        return {
            "total_entries": len(self.entries),
            "total_pages": len(self.pages),
            "categories": categories,
            "vault_id": self.obsidian_config.vault_id,
        }


# CLI utility
if __name__ == "__main__":
    from config import EcosystemConfig
    config = EcosystemConfig()
    builder = KnowledgeBuilder(config.obsidian, config.knowledge)
    
    # Test extraction
    test_messages = [
        {"role": "user", "content": "성능을 개선해주세요"},
        {"role": "assistant", "content": "아키텍처를 분석한 결과, 레이어 3의 이벤트 버스 성능 최적화를 통해 전체 throughput을 30% 향상시킬 수 있습니다. 이는 비동기 메시지 패턴을 개선하고 백프레셔 메커니즘을 도입하여 달성할 수 있습니다."},
        {"role": "assistant", "content": "val_bpb가 0.997에서 0.993으로 개선되었습니다. 이는 학습률을 0.04로 증가시킨 결과입니다."},
    ]
    
    entries = builder.extract_from_session(test_messages, "test_session")
    print(f"Extracted {len(entries)} entries")
    
    pages = builder.build_wiki_pages()
    print(f"Built {len(pages)} wiki pages")
    
    saved = builder.save_to_vault()
    print(f"Saved {len(saved)} files to vault")
    print(f"Stats: {builder.get_stats()}")
