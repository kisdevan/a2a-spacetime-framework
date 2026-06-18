# examples/

L0 Family CLI 활용 예제 스크립트.

각 스크립트는 분리된 임시 디렉토리를 사용하므로 시스템 `~/.a2a-families/`에 영향을 주지 않음.

## 스크립트

| # | 파일 | 주제 |
|---|------|------|
| 1 | `01_basic_family.py` | Family 생성, Trinity 멤버 추가, Ed25519 서명/검증, tamper 탐지 |
| 2 | `02_f2f_messaging.py` | 두 Family 간 F2F 메시징, 자동 서명 검증, 변조 메시지 거부 |
| 3 | `03_generational_upgrade.py` | Sentinel 회전, 세대교체 (v1→v2→v3), 평판 100% 승계, 계보 추적 |
| 4 | `04_export_import_verifyonly.py` | Export/Import, verify-only 모드, 공개키만으로 서명 검증 |
| 5 | `05_runtime_bridge.py` | 🆕 v2.1.3 — 로그인 인증 + FamilyRuntimeBridge end-to-end 데모 |

## 실행

```powershell
cd agent-ecosystem
$env:PYTHONIOENCODING="utf-8"   # Windows only

python examples/01_basic_family.py
python examples/02_f2f_messaging.py
python examples/03_generational_upgrade.py
python examples/04_export_import_verifyonly.py
python examples/05_runtime_bridge.py
```

또는 한 번에:

```powershell
Get-ChildItem examples/*.py | ForEach-Object { python $_.FullName }
```

## 요구사항

- Python ≥ 3.10
- `cryptography>=42.0`

## 학습 포인트

이 예제들은 다음을 보여줍니다:

1. **L0 캡슐화** — Family가 에이전트의 최소 단위
2. **Trinity 구조** — Sentinel 1 / Artisan N / Mentor N
3. **Ed25519 서명** — JWS 호환, 변조 불가
4. **F2F 메시징** — 가족 간 서명된 통신
5. **세대교체** — 평판 승계 + 계보 영속성
6. **Verify-only 모드** — 공개키만으로 검증 (개인키는 머신 로컬)

## 다음 단계

예제 실행 후:

```powershell
# CLI 로 직접 탐색
python -m family --help
python -m family create --name "My-Family" --creator-pohp "0xPoHPmyself"
python -m family list
```
