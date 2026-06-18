"""
family/auth.py
==============
사용자 계정 + 세션 + 감사 로그.

레이아웃::
    ~/.a2a-families/
    ├── users/
    │   ├── users.json          # { username -> UserAccount }
    │   └── sessions/
    │       └── {token}.json    # 활성 AuthSession
    └── audit.jsonl             # 권한 작업 기록 (append-only)

권한 모델 (Roles):
    signer    — Family 서명, F2F 전송
    operator  — signer 권한 + agent spawn/despawn
    admin     — operator 권한 + Sentinel rotation, 사용자 관리, 세대교체

Family 생성자는 자동으로 admin.
세션 기본 만료: 1시간.
패스워드 해싱: scrypt (n=2^14, r=8, p=1, dklen=32).
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import time
from dataclasses import dataclass, field
from typing import Any, Optional

# ── 상수 ────────────────────────────────────────────────────────────────

SCRYPT_N = 2 ** 14
SCRYPT_R = 8
SCRYPT_P = 1
DKLEN = 32

SESSION_TTL_SECONDS = 3600  # 1시간
TOKEN_BYTES = 32            # 64 hex chars

USERNAME_RE = re.compile(r"^[a-zA-Z0-9_\-]{3,32}$")
MIN_PASSWORD_LEN = 8

VALID_ROLES = ("signer", "operator", "admin")
ROLE_HIERARCHY = {"signer": 1, "operator": 2, "admin": 3}


# ── 예외 ────────────────────────────────────────────────────────────────

class AuthError(Exception):
    """인증/인가 실패의 베이스."""


class InvalidCredentials(AuthError):
    """잘못된 사용자명 또는 패스워드."""


class SessionExpired(AuthError):
    """세션 만료."""


class InsufficientRole(AuthError):
    """권한 부족."""


class UserExists(AuthError):
    """이미 존재하는 사용자명."""


class InvalidUsername(AuthError):
    """사용자명 형식 오류."""


class WeakPassword(AuthError):
    """패스워드 정책 위반."""


# ── 데이터 클래스 ───────────────────────────────────────────────────────

@dataclass
class UserAccount:
    """사용자 계정."""
    username: str
    salt_hex: str                # 16 바이트 salt
    hash_hex: str                # scrypt(password, salt) 결과
    created_ts: int
    # family_did -> 최고 role (string). 빈 dict = 어디에도 속하지 않음.
    family_roles: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "username": self.username,
            "salt_hex": self.salt_hex,
            "hash_hex": self.hash_hex,
            "created_ts": self.created_ts,
            "family_roles": dict(self.family_roles),
        }

    @classmethod
    def from_dict(cls, d: dict) -> "UserAccount":
        return cls(
            username=d["username"],
            salt_hex=d["salt_hex"],
            hash_hex=d["hash_hex"],
            created_ts=int(d.get("created_ts", 0)),
            family_roles=dict(d.get("family_roles", {})),
        )

    def verify_password(self, password: str) -> bool:
        salt = bytes.fromhex(self.salt_hex)
        expected = bytes.fromhex(self.hash_hex)
        actual = hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt,
            n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P, dklen=DKLEN,
        )
        return secrets.compare_digest(expected, actual)

    def role_for(self, family_did: str) -> Optional[str]:
        """해당 Family 에서의 role (없으면 None)."""
        return self.family_roles.get(family_did)

    def has_role(self, family_did: str, required: str) -> bool:
        """required role 이상을 가지고 있는지 (role hierarchy 적용)."""
        actual = self.role_for(family_did)
        if actual is None:
            return False
        return ROLE_HIERARCHY.get(actual, 0) >= ROLE_HIERARCHY.get(required, 0)


@dataclass
class AuthSession:
    """로그인 세션."""
    token: str                   # 64 hex chars
    username: str
    created_ts: int
    expires_ts: int
    # 세션 생성 시점에 사용자가 접근 가능했던 Family 목록 (스냅샷)
    family_dids: list[str] = field(default_factory=list)

    @property
    def is_expired(self) -> bool:
        return time.time() > self.expires_ts

    def to_dict(self) -> dict:
        return {
            "token": self.token,
            "username": self.username,
            "created_ts": self.created_ts,
            "expires_ts": self.expires_ts,
            "family_dids": list(self.family_dids),
        }

    @classmethod
    def from_dict(cls, d: dict) -> "AuthSession":
        return cls(
            token=d["token"],
            username=d["username"],
            created_ts=int(d["created_ts"]),
            expires_ts=int(d["expires_ts"]),
            family_dids=list(d.get("family_dids", [])),
        )


# ── 패스워드 해싱 ───────────────────────────────────────────────────────

def _hash_password(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P, dklen=DKLEN,
    )


def _validate_username(username: str) -> None:
    if not USERNAME_RE.match(username):
        raise InvalidUsername(
            "Username must be 3-32 chars, alphanumeric/dash/underscore"
        )


def _validate_password(password: str) -> None:
    if len(password) < MIN_PASSWORD_LEN:
        raise WeakPassword(
            f"Password must be at least {MIN_PASSWORD_LEN} characters"
        )


# ── UserStore ───────────────────────────────────────────────────────────

class UserStore:
    """
    파일 기반 사용자 저장소 + 세션 저장소.

    모든 변경은 원자적 (temp file + rename).
    """

    def __init__(self, base_dir: str) -> None:
        self.base_dir = base_dir
        self.users_dir = os.path.join(base_dir, "users")
        self.sessions_dir = os.path.join(self.users_dir, "sessions")
        self.users_path = os.path.join(self.users_dir, "users.json")
        os.makedirs(self.sessions_dir, exist_ok=True)

    # ── 사용자 DB ────────────────────────────────────────────────────

    def _load_users(self) -> dict[str, UserAccount]:
        if not os.path.exists(self.users_path):
            return {}
        try:
            with open(self.users_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
        except (json.JSONDecodeError, OSError):
            return {}
        return {u: UserAccount.from_dict(d) for u, d in raw.items()}

    def _save_users(self, users: dict[str, UserAccount]) -> None:
        os.makedirs(self.users_dir, exist_ok=True)
        tmp = self.users_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(
                {u: a.to_dict() for u, a in users.items()},
                f, indent=2, ensure_ascii=False,
            )
        os.replace(tmp, self.users_path)

    def get_user(self, username: str) -> Optional[UserAccount]:
        return self._load_users().get(username)

    def list_users(self) -> list[UserAccount]:
        return list(self._load_users().values())

    # ── 등록/로그인 ──────────────────────────────────────────────────

    def register(self, username: str, password: str) -> UserAccount:
        """새 사용자 등록. 중복 시 UserExists."""
        _validate_username(username)
        _validate_password(password)
        users = self._load_users()
        if username in users:
            raise UserExists(f"Username already exists: {username}")
        salt = secrets.token_bytes(16)
        h = _hash_password(password, salt)
        account = UserAccount(
            username=username,
            salt_hex=salt.hex(),
            hash_hex=h.hex(),
            created_ts=int(time.time()),
        )
        users[username] = account
        self._save_users(users)
        return account

    def login(
        self,
        username: str,
        password: str,
        ttl_seconds: int = SESSION_TTL_SECONDS,
    ) -> AuthSession:
        """인증 → 세션 토큰 발급. 실패 시 InvalidCredentials."""
        users = self._load_users()
        account = users.get(username)
        # 계정이 없어도 동일한 시간 소요 (timing attack 완화)
        if account is None:
            _hash_password(password, secrets.token_bytes(16))
            raise InvalidCredentials("Invalid username or password")
        if not account.verify_password(password):
            raise InvalidCredentials("Invalid username or password")

        now = int(time.time())
        session = AuthSession(
            token=secrets.token_hex(TOKEN_BYTES),
            username=username,
            created_ts=now,
            expires_ts=now + ttl_seconds,
            family_dids=list(account.family_roles.keys()),
        )
        self._save_session(session)
        return session

    def logout(self, token: str) -> bool:
        """세션 제거. 존재하지 않아도 silent."""
        path = self._session_path(token)
        if os.path.exists(path):
            os.remove(path)
            return True
        return False

    # ── 세션 ─────────────────────────────────────────────────────────

    def _session_path(self, token: str) -> str:
        return os.path.join(self.sessions_dir, f"{token}.json")

    def _save_session(self, session: AuthSession) -> None:
        path = self._session_path(session.token)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(session.to_dict(), f, indent=2, ensure_ascii=False)
        os.replace(tmp, path)

    def get_session(self, token: str) -> Optional[AuthSession]:
        """세션 조회. 만료 시 자동 삭제 후 None."""
        if not token:
            return None
        path = self._session_path(token)
        if not os.path.exists(path):
            return None
        try:
            with open(path, "r", encoding="utf-8") as f:
                session = AuthSession.from_dict(json.load(f))
        except (json.JSONDecodeError, OSError):
            return None
        if session.is_expired:
            try:
                os.remove(path)
            except OSError:
                pass
            return None
        return session

    def require_session(self, token: str) -> AuthSession:
        """세션 조회. 만료/없음 시 예외."""
        s = self.get_session(token)
        if s is None:
            raise SessionExpired("Session not found or expired. Please login again.")
        return s

    def cleanup_expired_sessions(self) -> int:
        """만료된 세션 파일 정리. 제거된 수 반환."""
        removed = 0
        if not os.path.exists(self.sessions_dir):
            return 0
        for name in os.listdir(self.sessions_dir):
            if not name.endswith(".json"):
                continue
            path = os.path.join(self.sessions_dir, name)
            try:
                with open(path, "r", encoding="utf-8") as f:
                    s = AuthSession.from_dict(json.load(f))
                if s.is_expired:
                    os.remove(path)
                    removed += 1
            except (json.JSONDecodeError, OSError, KeyError):
                # 손상된 파일도 제거
                try:
                    os.remove(path)
                    removed += 1
                except OSError:
                    pass
        return removed

    # ── 권한 부여 ────────────────────────────────────────────────────

    def grant_role(
        self,
        admin_username: str,
        target_username: str,
        family_did: str,
        role: str,
    ) -> UserAccount:
        """admin 이 target 사용자에게 role 부여. admin 권한 검증 포함."""
        if role not in VALID_ROLES:
            raise ValueError(f"Invalid role: {role}. Must be one of {VALID_ROLES}")
        users = self._load_users()
        admin = users.get(admin_username)
        target = users.get(target_username)
        if admin is None:
            raise AuthError(f"Admin user not found: {admin_username}")
        if target is None:
            raise AuthError(f"Target user not found: {target_username}")
        # admin 본인이 해당 family 의 admin 인지 확인
        if not admin.has_role(family_did, "admin"):
            raise InsufficientRole(
                f"User {admin_username} is not admin of family {family_did}"
            )
        target.family_roles[family_did] = role
        users[target_username] = target
        self._save_users(users)
        return target

    def assign_role_internal(
        self,
        username: str,
        family_did: str,
        role: str,
    ) -> None:
        """
        Family 생성자 자동 admin 부여용 (내부 전용).
        권한 검증 없이 username 에게 role 을 바로 할당.
        """
        if role not in VALID_ROLES:
            raise ValueError(f"Invalid role: {role}")
        users = self._load_users()
        account = users.get(username)
        if account is None:
            raise AuthError(f"User not found: {username}")
        # 기존 role 보다 낮은 role 로는 강등하지 않음
        existing = account.role_for(family_did)
        if existing and ROLE_HIERARCHY[existing] > ROLE_HIERARCHY[role]:
            return
        account.family_roles[family_did] = role
        users[username] = account
        self._save_users(users)


# ── AuditLog ────────────────────────────────────────────────────────────

class AuditLog:
    """JSONL append-only audit log."""

    def __init__(self, base_dir: str) -> None:
        self.path = os.path.join(base_dir, "audit.jsonl")

    def log(
        self,
        session: AuthSession,
        action: str,
        family_did: str,
        details: Optional[dict[str, Any]] = None,
    ) -> None:
        """감사 이벤트 기록."""
        entry = {
            "ts": int(time.time()),
            "username": session.username,
            "action": action,
            "family_did": family_did,
            "details": details or {},
        }
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def log_system(
        self,
        action: str,
        family_did: str,
        details: Optional[dict[str, Any]] = None,
    ) -> None:
        """시스템 이벤트 (예: Family 생성) 기록."""
        entry = {
            "ts": int(time.time()),
            "username": "(system)",
            "action": action,
            "family_did": family_did,
            "details": details or {},
        }
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def entries(self, limit: int = 100) -> list[dict]:
        """최근 감사 로그 (역순)."""
        if not os.path.exists(self.path):
            return []
        with open(self.path, "r", encoding="utf-8") as f:
            lines = [ln for ln in f if ln.strip()]
        # 마지막 limit 줄
        tail = lines[-limit:] if limit else lines
        out = []
        for ln in tail:
            try:
                out.append(json.loads(ln))
            except json.JSONDecodeError:
                continue
        return out


# ── 현재 세션 조회 헬퍼 ─────────────────────────────────────────────────

CURRENT_SESSION_FILE = "current_session"


def get_current_token(base_dir: str) -> Optional[str]:
    """`family login` 이 저장한 현재 세션 토큰."""
    path = os.path.join(base_dir, "users", CURRENT_SESSION_FILE)
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return None


def set_current_token(base_dir: str, token: str) -> None:
    """현재 세션 토큰을 디스크에 저장."""
    path = os.path.join(base_dir, "users", CURRENT_SESSION_FILE)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(token)
    os.replace(tmp, path)


def clear_current_token(base_dir: str) -> None:
    path = os.path.join(base_dir, "users", CURRENT_SESSION_FILE)
    if os.path.exists(path):
        os.remove(path)
