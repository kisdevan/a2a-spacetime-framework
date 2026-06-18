"""
family/runtime_bridge.py — Family ↔ A2A Runtime Bridge (v2.1.3)
================================================================

L0 Family CLI 세계와 L1-L5 A2A Runtime 세계를 잇는 다리.

- FamilyAgent: Family 멤버의 런타임 투영 (lightweight wrapper)
- FamilyRuntimeBridge: auth + family store + A2A runtime 통합 오케스트레이터

모든 권한 필요 연산(sign, f2f send, upgrade, spawn)은 AuthSession을 요구.
조회/검증 연산은 인증 없이 가능.

Example:
    bridge = FamilyRuntimeBridge()
    sess = bridge.login("alice", "pw")
    fam = bridge.create_family(sess, "Research", "0xPoHP...")
    member = bridge.spawn_member(sess, fam.short_id, "Coder-1", "artisan", ["python"])
    bundle = bridge.sign_as_family(sess, fam.short_id, "proposal ready")
"""

from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass, field
from typing import Optional

from .auth import (
    AuthSession, InsufficientRole, SessionExpired,
    UserStore, AuditLog, get_current_token,
)
from .crypto import FamilyCrypto
from .f2f import send_message, read_inbox, F2FMessage
from .model import Family, Member
from .store import FamilyStore, default_base_dir

logger = logging.getLogger("family.bridge")


# ── Exceptions ─────────────────────────────────────────────────────────

class BridgeError(Exception):
    """Base bridge error."""


class RuntimeNotStarted(BridgeError):
    """Tried to use runtime before start_runtime()."""


# ── FamilyAgent: lightweight runtime projection ────────────────────────

@dataclass
class FamilyAgentInfo:
    """Family 멤버의 런타임 메타데이터."""

    member: Member
    family: Family
    did: str
    name: str
    role: str
    capabilities: list[str]
    spawned_ts: float = field(default_factory=time.time)


class FamilyAgent:
    """
    Family 멤버의 런타임 투영.

    A2AAgent를 직접 상속하지 않고 lightweight wrapper로 구현 —
    Family 멤버는 passive 관찰자로 동작하며 실제 런타임 통합은
    bridge.start_runtime()이 담당.
    """

    def __init__(self, info: FamilyAgentInfo):
        self.info = info
        self.did = info.did
        self.name = info.name
        self.role = info.role
        self.capabilities = info.capabilities
        self.family_did = info.family.family_did
        self.messages_sent = 0
        self.messages_received = 0

    def announce(self) -> dict:
        """A2A ANNOUNCE 호환 payload 생성."""
        return {
            "did": self.did,
            "name": self.name,
            "family_did": self.family_did,
            "role": self.role,
            "capabilities": self.capabilities,
            "layer_tags": ["L0", "L1"],
        }

    def __repr__(self) -> str:
        return f"<FamilyAgent {self.name} ({self.role}) family={self.family_did[-8:]}>"


# ── Bridge ─────────────────────────────────────────────────────────────

class FamilyRuntimeBridge:
    """
    인증 + Family 영속성 + A2A Runtime 통합 오케스트레이터.
    """

    def __init__(
        self,
        base_dir: Optional[str] = None,
        project_path: Optional[str] = None,
        vault_path: Optional[str] = None,
    ):
        self.base_dir = base_dir or default_base_dir()
        self.store = FamilyStore(self.base_dir)
        self.user_store = UserStore(self.base_dir)
        self.audit = AuditLog(self.base_dir)

        # Runtime is lazy — only initialized on start_runtime()
        self._runtime = None
        self._agents: dict[str, FamilyAgent] = {}  # member_did -> FamilyAgent
        self.project_path = project_path
        self.vault_path = vault_path

    # ── Runtime lifecycle ──────────────────────────────────────────

    def start_runtime(self, threshold_hours: float = 2.0) -> dict:
        """
        A2ARuntime 초기화 (선택). Family 작업은 런타임 없이도 동작.

        Returns: {"runtime_started": bool, "default_agents": int}
        """
        try:
            from runtime import A2ARuntime  # type: ignore
        except ImportError as e:
            raise RuntimeNotStarted(
                "A2ARuntime을 찾을 수 없습니다. agent-ecosystem/ 디렉토리에서 실행하세요."
            ) from e

        self._runtime = A2ARuntime(
            project_path=self.project_path or ".",
            vault_path=self.vault_path or "obsidian-vault",
            threshold_hours=threshold_hours,
        )
        return {
            "runtime_started": True,
            "default_agents": len(self._runtime.agents),
        }

    @property
    def runtime(self):
        if self._runtime is None:
            raise RuntimeNotStarted("start_runtime()을 먼저 호출하세요.")
        return self._runtime

    # ── Auth ────────────────────────────────────────────────────────

    def register(self, username: str, password: str) -> str:
        """새 사용자 등록. Returns username."""
        account = self.user_store.register(username, password)
        self.audit.log_system("user_register", None, {"username": account.username})
        return account.username

    def login(self, username: str, password: str) -> AuthSession:
        """로그인. Returns AuthSession."""
        session = self.user_store.login(username, password)
        self.audit.log(session, "login", None, {})
        return session

    def logout(self, token: str) -> bool:
        """로그아웃."""
        ok = self.user_store.logout(token)
        self.audit.log_system("logout", None, {"success": ok})
        return ok

    def current_session(self) -> Optional[AuthSession]:
        """현재 CLI 세션 조회."""
        token = get_current_token(self.base_dir)
        if token is None:
            return None
        return self.user_store.get_session(token)

    # ── Family operations (auth-gated) ──────────────────────────────

    def create_family(
        self,
        session: AuthSession,
        name: str,
        creator_pohp: str,
        sentinel_name: str = "Sentinel",
        description: str = "",
    ) -> Family:
        """새 Family 생성. 생성자는 자동 admin."""
        fam = Family.create(
            family_name=name,
            creator_pohp=creator_pohp,
            sentinel_name=sentinel_name,
            description=description,
        )
        self.store.save(fam, generate_key_if_missing=True)

        # Auto-grant admin to creator
        self.user_store.assign_role_internal(
            session.username, fam.family_did, "admin"
        )
        self.audit.log(session, "family_create_admin", fam.family_did, {
            "family_name": name,
        })
        return fam

    def spawn_member(
        self,
        session: AuthSession,
        family: str,
        name: str,
        role: str = "artisan",
        capabilities: Optional[list[str]] = None,
    ) -> FamilyAgent:
        """
        Family에 멤버 추가 + FamilyAgent 인스턴스 생성.
        Requires: signer+ role on this family.
        """
        self._require_role(session, family, "signer")

        fam = self.store.load_by_query(family)
        member = fam.add_member(
            name=name,
            role=role,
            capabilities=capabilities or [],
        )
        self.store.save(fam, generate_key_if_missing=False)

        info = FamilyAgentInfo(
            member=member,
            family=fam,
            did=member.agent_did,
            name=name,
            role=role,
            capabilities=capabilities or [],
        )
        agent = FamilyAgent(info)
        self._agents[member.agent_did] = agent

        self.audit.log(session, "spawn_member", fam.family_did, {
            "member_name": name,
            "role": role,
            "agent_did": member.agent_did,
        })
        return agent

    def sign_as_family(
        self,
        session: AuthSession,
        family: str,
        message: str,
    ) -> dict:
        """
        Family 키로 메시지 서명. Requires: signer+ role.
        Returns {"signature": str, "family_did": str, "timestamp": int, ...}.
        """
        self._require_role(session, family, "signer")

        fam = self.store.load_by_query(family)
        bundle = FamilyCrypto.sign_message(
            keys_dir=self.store.keys_dir,
            family_did=fam.family_did,
            short_id=fam.short_id,
            message=message,
        )

        self.audit.log(session, "sign_as_family", fam.family_did, {
            "message_len": len(message),
            "signature_prefix": bundle.signature_b64url[:16],
        })
        return {
            "family_did": fam.family_did,
            "family_name": fam.family_name,
            "signature": bundle.signature_b64url,
            "timestamp": bundle.timestamp,
            "message": message,
        }

    def send_f2f(
        self,
        session: AuthSession,
        from_family: str,
        to_family: str,
        message: str,
    ) -> F2FMessage:
        """F2F 메시지 송신. Requires: signer+ role on from_family."""
        self._require_role(session, from_family, "signer")

        # Resolve DIDs before sending
        from_fam = self.store.load_by_query(from_family)
        to_fam = self.store.load_by_query(to_family)

        envelope = send_message(
            store=self.store,
            from_family_did=from_fam.family_did,
            to_family_did=to_fam.family_did,
            message=message,
        )

        self.audit.log(session, "f2f_send", from_fam.family_did, {
            "to_family": to_fam.family_did,
            "message_len": len(message),
        })
        return envelope

    def upgrade_family(
        self,
        session: AuthSession,
        family: str,
        new_name: Optional[str] = None,
        new_sentinel_did: Optional[str] = None,
    ) -> Family:
        """세대교체 (v_n → v_{n+1}). Requires: admin role.

        Returns: 새 Family 객체 (child). 원본은 archived 됨.
        """
        self._require_role(session, family, "admin")

        fam = self.store.load_by_query(family)
        old_gen = fam.generation
        child = fam.upgrade_generation(
            new_name=new_name,
            new_sentinel_did=new_sentinel_did,
        )

        # Save both: archived parent + new child
        self.store.save(fam, generate_key_if_missing=False)
        self.store.save(child, generate_key_if_missing=False)

        self.audit.log(session, "family_upgrade", child.family_did, {
            "old_gen": old_gen,
            "new_gen": child.generation,
        })
        return child

    # ── Read operations (no auth needed) ────────────────────────────

    def list_families(self, include_archived: bool = False) -> list[Family]:
        return self.store.list_families(include_archived=include_archived)

    def show_family(self, family: str) -> Family:
        return self.store.load_by_query(family)

    def verify_signature(
        self,
        family: str,
        message: str,
        signature: str,
    ) -> bool:
        """서명 검증 (인증 불필요)."""
        fam = self.store.load_by_query(family)
        return FamilyCrypto.verify_message(
            keys_dir=self.store.keys_dir,
            family_did=fam.family_did,
            short_id=fam.short_id,
            message=message,
            signature_b64url=signature,
        )

    def f2f_inbox(self, family: str, verify: bool = True) -> list[dict]:
        fam = self.store.load_by_query(family)
        return read_inbox(
            store=self.store,
            family_did=fam.family_did,
            verify=verify,
        )

    def list_agents(self) -> list[FamilyAgent]:
        """Spawn된 모든 FamilyAgent 반환."""
        return list(self._agents.values())

    # ── Audit ───────────────────────────────────────────────────────

    def audit_entries(self, limit: int = 100) -> list[dict]:
        return self.audit.entries(limit=limit)

    # ── Internal helpers ────────────────────────────────────────────

    def _require_role(
        self,
        session: AuthSession,
        family: str,
        min_role: str,
    ) -> None:
        """
        세션의 role 검증.

        Raises:
            InsufficientRole — role이 부족하거나 없을 때
            SessionExpired — 세션이 만료됐을 때
        """
        fam = self.store.load_by_query(family)

        if session.expires_ts < time.time():
            raise SessionExpired(f"Session for {session.username} expired")

        account = self.user_store.get_user(session.username)
        if account is None:
            raise InsufficientRole(
                f"User {session.username} not found"
            )

        role = account.family_roles.get(fam.family_did)
        if role is None:
            raise InsufficientRole(
                f"User {session.username} has no role on family {fam.short_id}"
            )

        role_rank = {"signer": 1, "operator": 2, "admin": 3}
        min_rank = role_rank.get(min_role, 0)
        user_rank = role_rank.get(role, 0)

        if user_rank < min_rank:
            raise InsufficientRole(
                f"User {session.username} has role '{role}' "
                f"but '{min_role}' or higher required"
            )

    # ── Async runtime helpers ──────────────────────────────────────

    def run_async_loop(self) -> None:
        """A2ARuntime의 메인 루프 실행 (default agents)."""
        rt = self.runtime
        asyncio.run(rt.run())
