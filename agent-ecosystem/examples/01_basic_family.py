#!/usr/bin/env python
# ==============================================================================
# examples/01_basic_family.py
# ==============================================================================
# 기본 Family 생성 + 멤버 추가 + 서명/검증
# ==============================================================================

"""
예제 1: Family 기본 워크플로
-----------------------------
1. 새 Family 생성 (Sentinel 자동 포함)
2. Artisan, Mentor 멤버 추가 (Trinity 완성)
3. Family 로서 메시지 서명
4. 서명 검증 (valid + tampered)

실행:
    python examples/01_basic_family.py
"""

from __future__ import annotations

import os
import sys
import tempfile

# agent-ecosystem/ 디렉토리를 path에 추가 (스크립트가 examples/ 에 있으므로)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
AGENT_ECO = os.path.dirname(SCRIPT_DIR)
sys.path.insert(0, AGENT_ECO)

# 분리된 임시 환경 (시스템 ~/.a2a-families/ 건드리지 않음)
tmp_home = tempfile.mkdtemp(prefix="a2a-example-")
os.environ["A2A_FAMILIES_HOME"] = tmp_home

from family.model import Family, Member
from family.store import FamilyStore
from family.crypto import FamilyCrypto


def banner(title: str) -> None:
    print(f"\n═══ {title} ══════════════════════════════════════════")


def main() -> int:
    print(f"Example home: {tmp_home}")

    store = FamilyStore()

    # ── 1단계: Family 생성 ──────────────────────────────────────
    banner("1. Family 생성")
    fam = Family.create(
        family_name="Research-Core",
        creator_pohp="0xPoHP_abc123def456",  # 실제 환경에서는 인간 서명
        sentinel_name="Sentinel-Alpha",
        description="Code research & wiki curation unit",
    )
    store.save(fam, generate_key_if_missing=True)

    print(f"  DID         : {fam.family_did}")
    print(f"  Short ID    : {fam.short_id}")
    print(f"  Sentinel    : {fam.sentinel_did}")
    print(f"  Private key : {FamilyCrypto.has_key(store.keys_dir, fam.short_id)}")

    # ── 2단계: Trinity 완성 (Artisan + Mentor 추가) ─────────────
    banner("2. Trinity 완성")
    artisan = fam.add_member(
        name="Coder-Alpha",
        role="artisan",
        capabilities=["python", "review", "testing"],
    )
    mentor = fam.add_member(
        name="Ethics-Mentor",
        role="mentor",
        capabilities=["ethics", "alignment"],
    )
    store.save(fam)

    print(f"  Members ({len(fam.members)}):")
    for m in fam.members:
        print(f"    [{m.role:8s}] {m.name:16s} caps={m.capabilities}")
    print(f"  Counts: {fam.member_count()}")

    # ── 3단계: Family 서명 ──────────────────────────────────────
    banner("3. Family 서명 (Sentinel 키로)")
    message = "proposal #42: upgrade EventBus to DynaTrust"
    bundle = FamilyCrypto.sign_message(
        keys_dir=store.keys_dir,
        family_did=fam.family_did,
        short_id=fam.short_id,
        message=message,
    )
    print(f"  Message    : {message!r}")
    print(f"  Algorithm  : {bundle.algorithm}")
    print(f"  Signature  : {bundle.signature_b64url[:64]}...")
    print(f"  Timestamp  : {bundle.timestamp}")

    # ── 4단계: 검증 (valid + tampered) ──────────────────────────
    banner("4. 검증 (valid + tampered)")

    # 4-1. 정상 검증
    ok = FamilyCrypto.verify_message(
        keys_dir=store.keys_dir,
        family_did=fam.family_did,
        short_id=fam.short_id,
        message=message,
        signature_b64url=bundle.signature_b64url,
    )
    print(f"  Valid message verify  : {'PASS' if ok else 'FAIL'}")

    # 4-2. 변조된 메시지 검증 (반드시 실패해야 함)
    tampered_ok = FamilyCrypto.verify_message(
        keys_dir=store.keys_dir,
        family_did=fam.family_did,
        short_id=fam.short_id,
        message=message + " TAMPERED",
        signature_b64url=bundle.signature_b64url,
    )
    print(f"  Tampered message verify: {'FAIL (BAD!)' if tampered_ok else 'PASS (rejected)'}")

    # ── 요약 ────────────────────────────────────────────────────
    banner("요약")
    print(f"  ✓ Family 생성 + 키 발급")
    print(f"  ✓ Trinity (1 Sentinel + 1 Artisan + 1 Mentor)")
    print(f"  ✓ Ed25519 서명 (JWS 호환)")
    print(f"  ✓ 변조 탐지 (tamper-evident)")
    print(f"\n  Family state: {tmp_home}/fam-{fam.short_id}.json")

    return 0 if ok and not tampered_ok else 1


if __name__ == "__main__":
    sys.exit(main())
