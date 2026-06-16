#!/usr/bin/env python
# ==============================================================================
# examples/03_generational_upgrade.py
# ==============================================================================
# 세대교체 (Generational Upgrade) — 평판 100% 승계 + 계보 추적
# ==============================================================================

"""
예제 3: 세대교체 (Generational Upgrade)
---------------------------------------
1. Family v1 생성 + 평판 부여
2. Sentinel 회전 (rotation) — 두 번째 Sentinel 승격
3. v1 → v2 세대교체 — 평판 100% 승계 확인
4. v2 → v3 한 단계 더 업그레이드
5. 계보(lineage) 조회

실행:
    python examples/03_generational_upgrade.py
"""

from __future__ import annotations

import os
import sys
import tempfile

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
AGENT_ECO = os.path.dirname(SCRIPT_DIR)
sys.path.insert(0, AGENT_ECO)

tmp_home = tempfile.mkdtemp(prefix="a2a-example-upg-")
os.environ["A2A_FAMILIES_HOME"] = tmp_home

from family.model import Family
from family.store import FamilyStore


def banner(title: str) -> None:
    print(f"\n═══ {title} ══════════════════════════════════════════")


def main() -> int:
    print(f"Example home: {tmp_home}")
    store = FamilyStore()

    # ── 1단계: Family v1 + 평판 부여 ───────────────────────────
    banner("1. Family v1 생성")
    fam = Family.create(
        family_name="Research-Core",
        creator_pohp="0xPoHP_abc",
        sentinel_name="Sentinel-Alpha",
    )
    # 외부 평판을 누적했다고 가정 (보통은 운영 중 자동 갱신)
    fam.family_reputation = 0.847
    store.save(fam)

    print(f"  DID         : {fam.family_did}")
    print(f"  Generation  : v{fam.generation}")
    print(f"  Reputation  : {fam.family_reputation:.3f}")
    print(f"  Sentinel    : {fam.sentinel_did}")

    # ── 2단계: 멤버 추가 + Sentinel 회전 ───────────────────────
    banner("2. Sentinel 회전 준비 (새 멤버 추가)")
    new_sentinel = fam.add_member(
        name="Sentinel-Beta",
        role="artisan",  # 처음엔 artisan 으로 추가
        capabilities=["acl", "signing"],
    )
    store.save(fam)
    print(f"  Added member: {new_sentinel.name} ({new_sentinel.agent_did})")

    promoted = fam.set_sentinel(new_sentinel.agent_did)
    store.save(fam)
    print(f"  Promoted    : {promoted.name} → sentinel")
    print(f"  Old sentinel: artisan 으로 강등")
    print(f"  Current sentinel_did: {fam.sentinel_did}")

    # ── 3단계: v1 → v2 세대교체 ─────────────────────────────────
    banner("3. v1 → v2 세대교체 (평판 100% 승계)")
    child = fam.upgrade_generation(new_name="Research-Core v2")
    # child 는 새 객체, fam 은 archived 됨
    store.save(child)

    print(f"  Parent (archived):")
    print(f"    Generation : v{fam.generation}")
    print(f"    Reputation : {fam.family_reputation:.3f}")
    print(f"    Archived   : {fam.archived}")
    print(f"  Child (active):")
    print(f"    Generation : v{child.generation}")
    print(f"    Reputation : {child.family_reputation:.3f}  (100% inherited)")
    print(f"    Parent DID : {child.parent_family_did}")
    print(f"    Same DID   : {child.family_did == fam.family_did}  (계보 연속성)")

    # ── 4단계: v2 → v3 ──────────────────────────────────────────
    banner("4. v2 → v3 한 단계 더")
    grandchild = child.upgrade_generation(new_name="Research-Core v3")
    store.save(grandchild)
    print(f"  Grandchild:")
    print(f"    Generation : v{grandchild.generation}")
    print(f"    Reputation : {grandchild.family_reputation:.3f}")
    print(f"    Lineage depth: {len(grandchild.lineage)}")

    # ── 5단계: 계보(lineage) 조회 ───────────────────────────────
    banner("5. 계보 (lineage) 조회")
    current = store.load(grandchild.short_id)
    print(f"  Family: {current.family_name}")
    print(f"  Current generation: v{current.generation}")
    print(f"  Lineage entries: {len(current.lineage)}")
    print()
    for entry in current.lineage:
        end = "→ (current)" if entry.end_ts is None else f"ended at {entry.end_ts}"
        marker = " ★" if entry.generation == current.generation else "  "
        print(f"{marker} gen {entry.generation} | sentinel={entry.sentinel_did[:32]}...")
        print(f"          {end}")

    # ── 검증 ────────────────────────────────────────────────────
    banner("검증")
    checks = [
        ("평판 100% 승계 (v1→v2)",
         abs(child.family_reputation - fam.family_reputation) < 1e-9),
        ("평판 100% 승계 (v2→v3)",
         abs(grandchild.family_reputation - child.family_reputation) < 1e-9),
        ("DID 영속성 (같은 family_did)",
         fam.family_did == child.family_did == grandchild.family_did),
        ("세대 증가 (1→2→3)",
         child.generation == 2 and grandchild.generation == 3),
        ("Lineage 깊이 = 3",
         len(grandchild.lineage) == 3),
        ("Parent 연결",
         grandchild.parent_family_did == child.family_did),
    ]
    all_pass = True
    for desc, ok in checks:
        mark = "✓" if ok else "✗"
        print(f"  {mark} {desc}")
        if not ok:
            all_pass = False

    banner("요약")
    print(f"  ✓ Trinity 회전 (old sentinel → artisan)")
    print(f"  ✓ 세대교체 (v_n → v_{{n+1}})")
    print(f"  ✓ 평판 100% 승계")
    print(f"  ✓ 계보 영속성 (같은 DID, generation 으로 버전 추적)")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
