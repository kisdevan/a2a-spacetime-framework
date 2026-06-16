#!/usr/bin/env python
# ==============================================================================
# examples/04_export_import_verifyonly.py
# ==============================================================================
# Export/Import + verify-only 모드 (공개키만 보유한 상태에서 검증)
# ==============================================================================

"""
예제 4: Export/Import + verify-only 모드
----------------------------------------
1. Family A 생성 + 서명
2. Family A export (공개키 포함, 개인키는 절대 외부 유출 안 함)
3. Family A import 를 다른 "머신" 으로 시뮬레이션
4. import 된 Family A는 verify-only (개인키 없음, 공개키만)
5. 서명은 검증 가능하지만 새 서명은 발급 불가
6. 공개키만 가지고도 F2F 메시지 출처 검증 가능

실행:
    python examples/04_export_import_verifyonly.py
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
AGENT_ECO = os.path.dirname(SCRIPT_DIR)
sys.path.insert(0, AGENT_ECO)

# 머신 1: 서명 머신
home_a = tempfile.mkdtemp(prefix="a2a-machine-A-")
# 머신 2: 검증 머신
home_b = tempfile.mkdtemp(prefix="a2a-machine-B-")

from family.model import Family
from family.store import FamilyStore
from family.crypto import FamilyCrypto


def banner(title: str) -> None:
    print(f"\n═══ {title} ══════════════════════════════════════════")


def main() -> int:
    print(f"Machine A (signing)   : {home_a}")
    print(f"Machine B (verifyonly): {home_b}")

    # ── 1단계: Machine A에서 Family 생성 + 서명 ─────────────────
    banner("1. Machine A — Family 생성 + 서명")
    os.environ["A2A_FAMILIES_HOME"] = home_a
    store_a = FamilyStore()

    fam_a = Family.create(
        family_name="Authoritative-Source",
        creator_pohp="0xPoHP_authoritative",
    )
    store_a.save(fam_a)

    message = "official statement #42"
    bundle = FamilyCrypto.sign_message(
        keys_dir=store_a.keys_dir,
        family_did=fam_a.family_did,
        short_id=fam_a.short_id,
        message=message,
    )
    sig_a = bundle.signature_b64url
    did_a = fam_a.family_did
    print(f"  Family DID : {did_a}")
    print(f"  Message    : {message!r}")
    print(f"  Signature  : {sig_a[:48]}...")
    print(f"  Private key: {FamilyCrypto.has_key(store_a.keys_dir, fam_a.short_id)}")

    # ── 2단계: Machine A에서 export ─────────────────────────────
    banner("2. Machine A — export (공개키만, 개인키는 머신에 잔류)")
    export_path = os.path.join(tempfile.gettempdir(), "family-export.json")
    export_bundle = {
        "schema": "a2a.family.v1",
        "family": fam_a.to_dict(),
        "public_key_pem": FamilyCrypto.load_public_pem(store_a.keys_dir, fam_a.short_id),
    }
    with open(export_path, "w", encoding="utf-8") as f:
        json.dump(export_bundle, f, indent=2, ensure_ascii=False)
    print(f"  Export file: {export_path}")
    print(f"  Contains private key: {'public_key_pem' in export_bundle and 'PRIVATE' in export_bundle['public_key_pem']}")
    print(f"  → Private key NEVER exported (verify-side only)")

    # ── 3단계: Machine B에서 import (verify-only) ───────────────
    banner("3. Machine B — import (verify-only)")
    os.environ["A2A_FAMILIES_HOME"] = home_b
    store_b = FamilyStore()

    with open(export_path, "r", encoding="utf-8") as f:
        loaded = json.load(f)
    fam_b = Family.from_dict(loaded["family"])
    store_b.save(fam_b, generate_key_if_missing=False)
    # 공개키만 write
    if loaded.get("public_key_pem") and FamilyCrypto.has_public_key(store_b.keys_dir, fam_b.short_id) is False:
        from family.crypto import FamilyCrypto as FC
        _, pub_path = FC.key_paths(store_b.keys_dir, fam_b.short_id)
        os.makedirs(os.path.dirname(pub_path), exist_ok=True)
        with open(pub_path, "w", encoding="utf-8") as f:
            f.write(loaded["public_key_pem"])

    print(f"  Imported DID       : {fam_b.family_did}")
    print(f"  DID matches        : {fam_b.family_did == did_a}")
    print(f"  Has PRIVATE key    : {FamilyCrypto.has_key(store_b.keys_dir, fam_b.short_id)}")
    print(f"  Has PUBLIC key     : {FamilyCrypto.has_public_key(store_b.keys_dir, fam_b.short_id)}")

    # ── 4단계: Machine B에서 서명 검증 ──────────────────────────
    banner("4. Machine B — Machine A 서명 검증")
    ok = FamilyCrypto.verify_message(
        keys_dir=store_b.keys_dir,
        family_did=fam_b.family_did,
        short_id=fam_b.short_id,
        message=message,
        signature_b64url=sig_a,
    )
    print(f"  Verify Machine A signature on Machine B: {'✓ VALID' if ok else '✗ INVALID'}")

    # ── 5단계: Machine B에서는 새 서명 발급 불가 ────────────────
    banner("5. Machine B — 새 서명 발급 시도 (거부되어야 함)")
    try:
        FamilyCrypto.sign_message(
            keys_dir=store_b.keys_dir,
            family_did=fam_b.family_did,
            short_id=fam_b.short_id,
            message="attacker tries to forge signature",
        )
        print("  ✗ FAIL: forged signature was issued!")
        forge_blocked = False
    except FileNotFoundError as e:
        print(f"  ✓ PASS: sign blocked — private key not found")
        forge_blocked = True

    # ── 6단계: 변조된 메시지 검증 (거부되어야 함) ───────────────
    banner("6. 변조된 메시지 검증 (거부되어야 함)")
    tampered_ok = FamilyCrypto.verify_message(
        keys_dir=store_b.keys_dir,
        family_did=fam_b.family_did,
        short_id=fam_b.short_id,
        message=message + " forged suffix",
        signature_b64url=sig_a,
    )
    print(f"  Tampered message verify: {'✗ ACCEPTED (BAD!)' if tampered_ok else '✓ REJECTED'}")

    # ── 정리 ────────────────────────────────────────────────────
    banner("요약")
    print("  ✓ Export = family state + public key (private key stays local)")
    print("  ✓ Import = verify-only (can verify, cannot sign)")
    print("  ✓ Forge blocked (no private key on verify-side)")
    print("  ✓ Tamper detection (Ed25519 anti-tamper)")
    print("\n  Use case: 여러 머신에서 같은 Family 서명을 검증해야 할 때")
    print("            (예: 감사, 모니터링, third-party 검증)")

    # cleanup
    shutil.rmtree(home_a, ignore_errors=True)
    shutil.rmtree(home_b, ignore_errors=True)
    os.remove(export_path)

    return 0 if (ok and forge_blocked and not tampered_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
