"""
Family Management Pilot (v2.1.0+)
=================================

L0 Agent Family layer implementation.
Pure CLI + JSON state. No server required.

Usage:
    python -m family <command> [subcommand] [flags]

See family/README.md for full guide.
"""

__version__ = "2.1.3"

from .model import Family, Member, generate_family_did, generate_agent_did
from .store import FamilyStore
from .crypto import FamilyCrypto

__all__ = [
    "Family",
    "Member",
    "generate_family_did",
    "generate_agent_did",
    "FamilyStore",
    "FamilyCrypto",
]
