# 🏛️ Human-Centric Web3 A2A AI Spacetime Framework

> 🌍 **Languages**: [한국어](README.md) · **English** (current)

> *"AI without humans is a closed system whose entropy is cut off, eventually reaching Heat Death."*

A relationship-centric Web3 Agent-to-Agent (A2A) agent ecosystem framework that treats humans as irreplaceable entropy sources (origin sources). The framework composes a Plurality agent republic using a 6-layer stack.

[![Version](https://img.shields.io/badge/version-v2.1.3-blue.svg)](CHANGELOG.md)
[![License](https://img.shields.io/badge/license-Apache%202.0-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-yellow.svg)](https://www.python.org/)
[![Layers](https://img.shields.io/badge/architecture-6%20layers-orange.svg)](#-architecture-6-layer-stack)

---

## 📐 Architecture (6-Layer Stack)

| Layer | Name | Core Idea | Academic Mapping |
|-------|------|-----------|------------------|
| **L0** | Agent Family (Pre-Ontological) | Family = minimum encapsulation unit | Tönnies + Confucian 家 + Magentic-One |
| **L1** | Ontological | Mitdasein + Agent Card | Heidegger + W3C DID + A2A v1.0 |
| **L2** | Physical / Cryptography | Spacetime causality + PoTG | Minkowski + VDF |
| **L3** | Software | Event-driven + Dynamic Gating | Lamport + EigenTrust + YC3 |
| **L4** | Socio-Political | Quadratic voting + Separation of powers | Rousseau/Montesquieu/Weyl + Plurality |
| **L5** | Ultimate Anchor (仁) | Human = entropy source | Confucius (仁) + Shannon + Landauer |

---

## 📦 Current Version

**v2.1.3 "Plurality P1"** — Family CLI + Auth Bridge (Login Auth + scrypt + RBAC + Audit Log)

| Version | Codename | Highlights | Status |
|---|---|---|---|
| v1.0.0 | Eden | Initial MVP | ✅ |
| v2.0.0 | Plurality | P0 upgrades (Signed Cards, YC3, CO-QF) | ✅ |
| v2.0.1 | Plurality | QA deep review | ✅ |
| v2.1.0 | Plurality P1 | DynaTrust + MACI v3.0 + TrustFlow + Semaphore + JSON-RPC | ✅ |
| v2.1.1 | Plurality P1 | L0 Family pilot CLI | ✅ |
| v2.1.2 | Plurality P1 | QA bug fixes + PyPI packaging + 4 examples | ✅ |
| **v2.1.3** | **Plurality P1** | **Family-Runtime Bridge + Login Auth** | **✅ Current** |
| v2.2.0 | Continuum | TEE heartbeat, F2F network, CLI server mode (planned) | 🔜 |

See [CHANGELOG.md](CHANGELOG.md) for full history.

---

## 🚀 Quick Start

### 1. Requirements

- **Python 3.10+** ([download](https://www.python.org/downloads/))
- **pip** (auto-included with Python)
- **Git** ([download](https://git-scm.com/downloads))

### 2. Clone the Repository

```bash
git clone https://github.com/<owner>/a2a-spacetime-framework.git
cd a2a-spacetime-framework
```

### 3. Create a Virtual Environment (recommended)

```bash
# Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install the Package

```bash
# Install from local source (auto-installs all dependencies)
pip install ./agent-ecosystem

# Or in development mode (changes reflect immediately)
pip install -e ./agent-ecosystem
```

Dependencies:
- `cryptography>=42.0` (Ed25519 signatures, scrypt hashing)
- `pyflakes>=2.4` (static checks, dev only)

### 5. Verify Installation

```bash
# Check the Family CLI entry point
a2a-family --version
# Output: family 2.1.3

# Or run as a module
python -m family --version
```

---

## 🎯 Usage Guide

### A. Family CLI (L0 — Manage Families from the Terminal)

A Family is the minimum encapsulation unit for agents. It follows the Trinity structure (Sentinel 1 + Artisan N + Mentor N).

#### A1. Create a Family + Compose Members

```bash
# Create a new Family
a2a-family create --name "Research-Core" --creator-pohp "0xPoHPabc123..."

# Add Trinity members
a2a-family add-member Research-Core --name "Coder-1" --role artisan --capabilities python,review
a2a-family add-member Research-Core --name "Ethics-1" --role mentor --capabilities ethics

# Inspect
a2a-family list
a2a-family show Research-Core
```

#### A2. Sign and Verify (Ed25519, JWS-compatible)

```bash
# Sign with Family key
a2a-family sign Research-Core --message "proposal #42 ready" --format json

# Verify (exit code 0 = valid, 2 = invalid)
a2a-family verify Research-Core --message "proposal #42 ready" --signature "<signature_b64>"

# Extract public key
a2a-family pubkey Research-Core
```

#### A3. Family-to-Family (F2F) Messaging

```bash
# Create a second Family
a2a-family create --name "QA-Family" --creator-pohp "0xPoHPxyz789..."

# Send a signed F2F message
a2a-family f2f send Research-Core QA-Family --message "please review proposal #42"

# Read recipient's inbox (auto-verifies signatures)
a2a-family f2f inbox QA-Family
```

#### A4. Generational Upgrade

```bash
# v1 → v2 (100% reputation inheritance, lineage continuity)
a2a-family upgrade Research-Core --new-name "Research-Core v2"

# View lineage history
a2a-family lineage Research-Core
```

### B. Login Authentication (v2.1.3 — Family-Runtime Bridge)

scrypt password hashing + 1-hour session tokens + 3-tier RBAC + audit log.

```bash
# 1. Register a user (password ≥ 8 chars)
a2a-family user register --username alice --password password123

# 2. Login (session is auto-saved)
a2a-family user login --username alice --password password123

# 3. Create a Family (alice auto-becomes admin)
a2a-family create --name "My-Family" --creator-pohp "0xPoHPalice..."
# Output shows: "Admin: alice (auto-granted)"

# 4. Grant roles (admin only)
a2a-family user register --username bob --password password456
a2a-family user grant My-Family --username bob --role signer

# 5. Show current user
a2a-family user whoami

# 6. View audit log
a2a-family user audit
```

**Role hierarchy**:

| Role | Permissions |
|---|---|
| `signer` (rank 1) | Sign, spawn members, send F2F |
| `operator` (rank 2) | signer perms + read/stats |
| `admin` (rank 3) | operator + upgrade, grant roles, delete |

Family creator becomes **admin automatically**.

### C. FamilyRuntimeBridge (Python API)

```python
from family.runtime_bridge import FamilyRuntimeBridge

bridge = FamilyRuntimeBridge()

# Login
sess = bridge.login("alice", "password123")

# Create a Family (alice auto-admin)
fam = bridge.create_family(sess, "Research-Core", "0xPoHPalice")

# Spawn a member (requires signer+ role)
agent = bridge.spawn_member(sess, fam.short_id, "Coder-1", "artisan", ["python"])

# Sign as Family (requires signer+ role)
bundle = bridge.sign_as_family(sess, fam.short_id, "proposal ready")

# Send F2F message
env = bridge.send_f2f(sess, fam.short_id, "QA-Family", "please review")

# Generational upgrade (admin only)
child = bridge.upgrade_family(sess, fam.short_id, new_name="Research-Core v2")
```

### D. A2A Runtime (Full L1-L5 Stack)

```bash
cd agent-ecosystem
python test_e2e.py        # 6-layer end-to-end verification
python runtime.py status  # Print runtime status
python runtime.py cycle   # Run a single full cycle
```

### E. Example Scripts

```bash
cd agent-ecosystem

python examples/01_basic_family.py                  # Family + signing
python examples/02_f2f_messaging.py                 # F2F messaging
python examples/03_generational_upgrade.py          # Generational upgrade
python examples/04_export_import_verifyonly.py      # Export/Import
python examples/05_runtime_bridge.py                # 🆕 Auth + Bridge end-to-end
```

All examples use isolated temp directories and do not affect your system `~/.a2a-families/`.

---

## 📁 Repository Layout

```
a2a-spacetime-framework/
├── agent-ecosystem/              # Main framework
│   ├── a2a/                      # L1-L3 protocol
│   │   ├── protocol.py           # DID, AgentCard, JWS, PoTG, Semaphore, JSON-RPC
│   │   ├── event_bus.py          # EigenTrust, DynaTrust, TrustFlow, Dynamic Gating
│   │   └── agent_base.py         # A2AAgent base class
│   ├── family/                   # L0 Family CLI
│   │   ├── model.py              # Family, Member, LineageEntry
│   │   ├── store.py              # JSON persistence
│   │   ├── crypto.py             # Ed25519 (reuses a2a.protocol)
│   │   ├── f2f.py                # F2F messaging
│   │   ├── auth.py               # 🆕 v2.1.3: scrypt + sessions + RBAC
│   │   ├── runtime_bridge.py     # 🆕 v2.1.3: FamilyRuntimeBridge
│   │   ├── cli.py                # argparse entry point
│   │   └── commands/             # 27+ commands
│   ├── agents/                   # L4-L5 agents (Governor, Human Anchor, ...)
│   ├── examples/                 # 5 learning examples
│   ├── obsidian-vault/           # LLM WIKI (40+ pages, Korean)
│   ├── runtime.py                # A2ARuntime (6 default agents)
│   ├── orchestrator.py           # Main orchestrator
│   ├── test_e2e.py               # E2E test
│   ├── pyproject.toml            # PyPI packaging
│   └── README.md                 # PyPI package description
├── CHANGELOG.md                  # Version history
├── VERSION                       # Current version (2.1.3)
├── LICENSE                       # Apache 2.0
└── README.md                     # This file
```

### State Directory (`~/.a2a-families/`)

The global directory where all Family CLI state is stored.

```
~/.a2a-families/
├── index.json                    # Family lookup index
├── fam-{short_id}.json           # Family state (one file per Family)
├── keys/
│   ├── fam-{short_id}.pem        # Ed25519 private key (chmod 600)
│   └── fam-{short_id}.pub.pem    # Public key
├── f2f/
│   └── inbox-{short_id}.jsonl    # F2F message inbox
├── users/                        # 🆕 v2.1.3
│   ├── users.json                # {username -> UserAccount}
│   ├── current_session           # CLI session token
│   └── sessions/{token}.json     # Active AuthSessions
└── audit.jsonl                   # 🆕 v2.1.3 — append-only audit log
```

**Override**: `--home <path>` flag or `A2A_FAMILIES_HOME` environment variable.

---

## 🧪 Verification

### Automated Tests

```bash
cd agent-ecosystem

# 1. Static analysis (all files exit 0)
python -m pyflakes a2a/ family/ agents/ runtime.py

# 2. A2A 6-layer end-to-end scenario
python test_e2e.py

# 3. All examples (5)
for f in examples/*.py; do python "$f"; done
```

### Verification Status (v2.1.3)

- **pyflakes**: All new/modified files exit 0
- **Family CLI smoke**: 31 scenarios PASS
- **auth smoke** (v2.1.3): 9 scenarios PASS
- **bridge integration** (v2.1.3): 10 scenarios PASS
- **Examples e2e**: All 5 examples PASS
- **v2.1.0 regression**: `test_e2e.py` MVP COMPLETE maintained

---

## 🩺 Troubleshooting

### Garbled output on Windows (Korean/emoji)

```powershell
$env:PYTHONIOENCODING="utf-8"
$env:PYTHONUTF8="1"
```

Persist in your PowerShell profile:
```powershell
notepad $PROFILE
# Add:
# $env:PYTHONIOENCODING="utf-8"
# $env:PYTHONUTF8="1"
```

### `ModuleNotFoundError: No module named 'family'`

Make sure you're running from the `agent-ecosystem/` directory:
```bash
cd agent-ecosystem
python -m family --help
```

Or install the package and use the entry point:
```bash
pip install ./agent-ecosystem
a2a-family --help
```

### `cryptography` import error

Your version may be too old:
```bash
pip install --upgrade cryptography
# Minimum required: cryptography >= 42.0
# Recommended: cryptography >= 46.0
```

### Reset corrupted Family state

```bash
# Check state directory path
python -c "from family.store import default_base_dir; print(default_base_dir())"

# Backup then reset
mv ~/.a2a-families ~/.a2a-families.backup
# Now start fresh
```

### Session token expired

v2.1.3 sessions have a 1-hour TTL. When expired:
```bash
a2a-family user whoami
# (session expired or invalid) → log in again:
a2a-family user login --username <name> --password <pw>
```

### `permission denied` on `keys/*.pem`

```bash
# Windows
icacls keys\fam-*.pem /inheritance:r /grant:r "$env:USERNAME:(R)"

# macOS / Linux
chmod 600 ~/.a2a-families/keys/fam-*.pem
```

---

## 📜 License

[Apache License 2.0](LICENSE) — Free use, modification, and distribution. Commercial use permitted.

---

## 🤝 Contributing

This is an open-source project. Issues and PRs welcome.

### Basic Flow

1. Fork & clone
2. Branch: `git checkout -b feature/<name>`
3. Commit (semantic message)
4. Ensure `python -m pyflakes` + `python test_e2e.py` pass
5. Open a PR

### Commit Message Convention

```
<type>(<layer>): <subject>

- type: feat | fix | docs | refactor | test | chore
- layer: L0 | L1 | L2 | L3 | L4 | L5 | core | docs
```

Examples:
```
feat(L0): add scrypt-based password hashing
fix(L1): correct JWS verification bypass
docs(L0): update Family CLI usage examples
```

---

## 🗺️ Roadmap

- **v2.0.0 "Plurality"** ✅ — P0 upgrades (Signed Cards, YC3, CO-QF)
- **v2.0.1** ✅ — QA fixes (signature verification bypass, CO-QF math, dead code)
- **v2.1.0 "Plurality P1"** ✅ — DynaTrust, TrustFlow, Semaphore v4, MACI v3.0, A2A JSON-RPC
- **v2.1.1 "Plurality P1"** ✅ — L0 Family pilot CLI + wiki refresh
- **v2.1.2 "Plurality P1"** ✅ — QA deep review (5 bug fixes) + PyPI packaging + 4 examples
- **v2.1.3 "Plurality P1"** ✅ — Family-Runtime Bridge + login auth (scrypt + sessions + RBAC + audit log)
- **v2.2.0 "Continuum"** 🔜 — TEE heartbeat, F2F network, Family CLI server mode, academic paper

---

## 📚 Further Reading

- **[CHANGELOG.md](CHANGELOG.md)** — Detailed version history
- **[agent-ecosystem/README.md](agent-ecosystem/README.md)** — PyPI package description
- **[agent-ecosystem/family/README.md](agent-ecosystem/family/README.md)** — Family CLI detailed guide
- **[agent-ecosystem/examples/README.md](agent-ecosystem/examples/README.md)** — Example learning guide
- **[agent-ecosystem/obsidian-vault/](agent-ecosystem/obsidian-vault/)** — LLM WIKI (40+ pages, mostly Korean)
  - [v2.1.3 Family-Runtime Bridge (Login Auth)](agent-ecosystem/obsidian-vault/00-Home/v2.1.3%20Family-Runtime%20Bridge%20%28Login%20Auth%29.md)
  - [v2.1.2 Family CLI Verification Report](agent-ecosystem/obsidian-vault/00-Home/v2.1.2%20Family%20CLI%20검증%20리포트.md)
  - [L0 - Agent Family Layer](agent-ecosystem/obsidian-vault/01-Layers/L0%20-%20에이전트%20가족%20레이어.md)

---

## 📞 Contact

- **Issues**: [GitHub Issues](../../issues)
- **Discussions**: [GitHub Discussions](../../discussions)

---

<p align="center">
  <sub>Built with 🌿 by the A2A Spacetime Framework contributors.</sub>
</p>
