"""
Improvement Engine Agent
========================
Analyzes the project and agent code to suggest and apply improvements.
Follows the autoresearch methodology: measure → experiment → keep/discard.

Improvement Types:
- Code optimization (performance, memory)
- Pattern alignment (consistent conventions)
- Documentation updates
- Configuration tuning
- Architecture simplification
"""

import json
import shutil
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, field, asdict
from enum import Enum

from config import ImprovementConfig, EcosystemConfig


class ImprovementType(Enum):
    PERFORMANCE = "performance"
    PATTERN = "pattern"
    DOCUMENTATION = "documentation"
    CONFIGURATION = "configuration"
    ARCHITECTURE = "architecture"
    SIMPLIFICATION = "simplification"


class RiskLevel(Enum):
    SAFE = "safe"           # No functional change, documentation only
    LOW = "low"             # Minor change, easily reversible
    MEDIUM = "medium"       # Functional change, needs testing
    HIGH = "high"           # Significant change, needs careful review


@dataclass
class Improvement:
    """A suggested or applied improvement."""
    improvement_id: str
    title: str
    description: str
    improvement_type: ImprovementType
    risk_level: RiskLevel
    target_file: str
    original_content: str = ""
    suggested_content: str = ""
    rationale: str = ""
    status: str = "suggested"   # suggested, applied, discarded, reverted
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    applied_at: Optional[str] = None
    result: Optional[str] = None    # success, failure, regression
    metric_before: Optional[float] = None
    metric_after: Optional[float] = None
    
    def __post_init__(self):
        if not self.improvement_id:
            content_hash = hashlib.md5(
                f"{self.title}:{self.target_file}".encode()
            ).hexdigest()[:8]
            self.improvement_id = f"imp-{content_hash}"


@dataclass
class ImprovementCycleResult:
    """Result of a complete improvement cycle."""
    cycle_id: str
    started_at: str
    completed_at: str
    suggestions_total: int
    applied_count: int
    discarded_count: int
    reverted_count: int
    improvements: list
    summary: str


class ImprovementEngine:
    """
    Analyzes project code and suggests/applies improvements.
    
    Follows the autoresearch methodology:
    1. Analyze current state (metrics, patterns)
    2. Generate improvement suggestions
    3. Apply safe improvements automatically
    4. Log results for review
    
    Usage:
        engine = ImprovementEngine(config)
        suggestions = engine.analyze_project()
        results = engine.apply_improvements(suggestions)
    """

    def __init__(self, config: ImprovementConfig, ecosystem_config: EcosystemConfig):
        self.config = config
        self.ecosystem_config = ecosystem_config
        self.project_path = Path(ecosystem_config.project_path)
        self.log_file = Path(config.improvement_log)
        self.improvements: list[Improvement] = []
        self._load_history()

    def _load_history(self):
        """Load improvement history from log file."""
        if self.log_file.exists():
            with open(self.log_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        data = json.loads(line)
                        data["improvement_type"] = ImprovementType(data["improvement_type"])
                        data["risk_level"] = RiskLevel(data["risk_level"])
                        self.improvements.append(Improvement(**data))

    def _log_improvement(self, improvement: Improvement):
        """Log an improvement to the JSONL file."""
        data = self._serialize_improvement(improvement)
        
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(data, ensure_ascii=False) + "\n")

    @staticmethod
    def _serialize_improvement(improvement: Improvement) -> dict:
        """Serialize an Improvement to a plain dict with enum values as strings."""
        data = asdict(improvement)
        data["improvement_type"] = data["improvement_type"].value if isinstance(data["improvement_type"], ImprovementType) else data["improvement_type"]
        data["risk_level"] = data["risk_level"].value if isinstance(data["risk_level"], RiskLevel) else data["risk_level"]
        return data

    def analyze_project(self) -> list[Improvement]:
        """
        Analyze the project and generate improvement suggestions.
        
        Returns:
            List of Improvement objects with suggestions
        """
        suggestions = []
        
        for target_file in self.config.target_files:
            file_path = self.project_path / target_file
            if not file_path.exists():
                continue
            
            content = file_path.read_text(encoding="utf-8")
            
            # Analyze based on file type
            if target_file == "train.py":
                suggestions.extend(self._analyze_training(content))
            elif target_file == "prepare.py":
                suggestions.extend(self._analyze_data_prep(content))
            elif target_file == "program.md":
                suggestions.extend(self._analyze_program(content))
        
        # General project analysis
        suggestions.extend(self._analyze_project_structure())
        
        return suggestions

    def _analyze_training(self, content: str) -> list[Improvement]:
        """Analyze the training script for improvements."""
        suggestions = []
        
        # Check for optimization opportunities
        if "gc.disable()" in content:
            suggestions.append(Improvement(
                improvement_id="",
                title="GC Management Review",
                description="Training script disables GC after step 0. Consider if periodic GC intervals are optimal.",
                improvement_type=ImprovementType.PERFORMANCE,
                risk_level=RiskLevel.LOW,
                target_file="train.py",
                rationale="GC freeze/disable pattern may need tuning based on model size",
            ))
        
        # Check learning rate schedule
        if "WARMDOWN_RATIO" in content:
            current_ratio = None
            for line in content.split("\n"):
                if "WARMDOWN_RATIO" in line and "=" in line:
                    try:
                        current_ratio = float(line.split("=")[1].strip().split("#")[0].strip())
                    except (ValueError, IndexError):
                        pass
            
            if current_ratio is not None:
                suggestions.append(Improvement(
                    improvement_id="",
                    title="Learning Rate Schedule Tuning",
                    description=f"Current warmdown ratio is {current_ratio}. Consider experimenting with different values.",
                    improvement_type=ImprovementType.CONFIGURATION,
                    risk_level=RiskLevel.LOW,
                    target_file="train.py",
                    rationale="LR schedule significantly impacts final model quality in fixed-time training",
                ))
        
        # Check weight decay
        if "WEIGHT_DECAY" in content:
            suggestions.append(Improvement(
                improvement_id="",
                title="Weight Decay Analysis",
                description="Weight decay is applied with cautious masking. Verify if the decay rate matches model complexity.",
                improvement_type=ImprovementType.CONFIGURATION,
                risk_level=RiskLevel.MEDIUM,
                target_file="train.py",
                rationale="Weight decay interacts with model size and batch size",
            ))
        
        return suggestions

    def _analyze_data_prep(self, content: str) -> list[Improvement]:
        """Analyze the data preparation script."""
        suggestions = []
        
        # Read-only analysis only (prepare.py is fixed)
        if "MAX_SEQ_LEN = 2048" in content:
            suggestions.append(Improvement(
                improvement_id="",
                title="Sequence Length Consideration",
                description="Current MAX_SEQ_LEN is 2048. This is a fixed constant but worth documenting the tradeoffs.",
                improvement_type=ImprovementType.DOCUMENTATION,
                risk_level=RiskLevel.SAFE,
                target_file="prepare.py",
                rationale="Longer sequences improve language modeling but increase memory quadratically",
            ))
        
        return suggestions

    def _analyze_program(self, content: str) -> list[Improvement]:
        """Analyze the program.md (agent instructions)."""
        suggestions = []
        
        if "simplicity" not in content.lower():
            suggestions.append(Improvement(
                improvement_id="",
                title="Add Simplicity Criterion",
                description="Program instructions should explicitly state the simplicity criterion from autoresearch methodology.",
                improvement_type=ImprovementType.DOCUMENTATION,
                risk_level=RiskLevel.SAFE,
                target_file="program.md",
                rationale="Clear instructions about simplicity prevent over-engineering",
            ))
        
        return suggestions

    def _analyze_project_structure(self) -> list[Improvement]:
        """Analyze overall project structure."""
        suggestions = []
        
        # Check for results.tsv
        results_file = self.project_path / "results.tsv"
        if not results_file.exists():
            suggestions.append(Improvement(
                improvement_id="",
                title="Initialize Results Log",
                description="Create results.tsv with header row to start tracking experiments.",
                improvement_type=ImprovementType.DOCUMENTATION,
                risk_level=RiskLevel.SAFE,
                target_file="results.tsv",
                original_content="",
                suggested_content="commit\tval_bpb\tmemory_gb\tstatus\tdescription\n",
                rationale="Tracking experiments is fundamental to the autoresearch methodology",
            ))
        
        # Check for .gitignore
        gitignore = self.project_path / ".gitignore"
        if gitignore.exists():
            gitignore_content = gitignore.read_text(encoding="utf-8")
            if "results.tsv" not in gitignore_content:
                suggestions.append(Improvement(
                    improvement_id="",
                    title="Add results.tsv to .gitignore",
                    description="Results TSV should not be committed per autoresearch methodology.",
                    improvement_type=ImprovementType.PATTERN,
                    risk_level=RiskLevel.SAFE,
                    target_file=".gitignore",
                    rationale="program.md specifies results.tsv should remain untracked",
                ))
        
        return suggestions

    def apply_improvement(self, improvement: Improvement) -> Improvement:
        """
        Apply a single improvement.
        
        Args:
            improvement: The improvement to apply
        Returns:
            Updated improvement with result
        """
        target_path = self.project_path / improvement.target_file
        
        # Create backup if needed
        if self.config.backup_before_change and target_path.exists():
            backup_dir = self.project_path / ".improvement_backups"
            backup_dir.mkdir(exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = backup_dir / f"{improvement.target_file}.{timestamp}.bak"
            shutil.copy2(target_path, backup_path)
        
        try:
            if improvement.suggested_content and improvement.target_file:
                # Write the suggested content
                if self.ecosystem_config.dry_run:
                    improvement.result = "dry_run"
                    improvement.status = "suggested"
                else:
                    target_path.parent.mkdir(parents=True, exist_ok=True)
                    target_path.write_text(improvement.suggested_content, encoding="utf-8")
                    improvement.result = "success"
                    improvement.status = "applied"
                    improvement.applied_at = datetime.now().isoformat()
            else:
                improvement.status = "documented"
                improvement.result = "success"
        
        except Exception as e:
            improvement.result = f"failure: {str(e)}"
            improvement.status = "failed"
        
        self._log_improvement(improvement)
        return improvement

    def apply_improvements(self, suggestions: list[Improvement]) -> ImprovementCycleResult:
        """
        Apply a batch of improvements based on risk level.
        
        Args:
            suggestions: List of improvements to evaluate
        Returns:
            ImprovementCycleResult with summary
        """
        cycle_id = f"cycle-{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        started_at = datetime.now().isoformat()
        
        applied = []
        discarded = []
        reverted = []
        
        for suggestion in suggestions[:self.config.max_suggestions]:
            if suggestion.risk_level == RiskLevel.SAFE:
                result = self.apply_improvement(suggestion)
                if result.status == "applied" or result.status == "documented":
                    applied.append(result)
                else:
                    reverted.append(result)
            elif suggestion.risk_level == RiskLevel.LOW and self.config.auto_apply_safe:
                result = self.apply_improvement(suggestion)
                if result.status == "applied":
                    applied.append(result)
                else:
                    reverted.append(result)
            else:
                suggestion.status = "discarded"
                discarded.append(suggestion)
                self._log_improvement(suggestion)
        
        completed_at = datetime.now().isoformat()
        
        summary = (
            f"Improvement cycle {cycle_id}: "
            f"{len(applied)} applied, {len(discarded)} discarded, {len(reverted)} reverted "
            f"out of {len(suggestions)} suggestions."
        )
        
        return ImprovementCycleResult(
            cycle_id=cycle_id,
            started_at=started_at,
            completed_at=completed_at,
            suggestions_total=len(suggestions),
            applied_count=len(applied),
            discarded_count=len(discarded),
            reverted_count=len(reverted),
            improvements=[self._serialize_improvement(i) for i in applied + discarded + reverted],
            summary=summary,
        )

    def get_history(self) -> list[dict]:
        """Get the full improvement history."""
        return [self._serialize_improvement(i) for i in self.improvements]

    def get_stats(self) -> dict:
        """Get improvement engine statistics."""
        status_counts = {}
        for imp in self.improvements:
            status_counts[imp.status] = status_counts.get(imp.status, 0) + 1
        
        return {
            "total_improvements": len(self.improvements),
            "by_status": status_counts,
            "last_improvement": self.improvements[-1].created_at if self.improvements else None,
        }


# CLI utility
if __name__ == "__main__":
    from config import EcosystemConfig
    config = EcosystemConfig()
    engine = ImprovementEngine(config.improvement, config)
    
    suggestions = engine.analyze_project()
    print(f"Found {len(suggestions)} improvement suggestions:")
    for s in suggestions:
        print(f"  [{s.risk_level.value}] {s.title}: {s.description[:80]}")
    
    if suggestions:
        result = engine.apply_improvements(suggestions)
        print(f"\nApplied: {result.applied_count}, Discarded: {result.discarded_count}")
        print(result.summary)
