# 🏠 Family Management CLI (Pilot)

> L0 Agent Family layer — local management pilot for the Human-Centric Web3 A2A AI Spacetime Framework.

Pure CLI, no server. Manages Families as JSON state files on disk.

## Quick Start

```powershell
cd agent-ecosystem
$env:PYTHONIOENCODING="utf-8"   # Windows only
python -m family --version
python -m family create --name "Research-Core" --creator-pohp "0xPoHPabc123..."
```

## State Location

Default: `~/.a2a-families/` (global, all projects).

Override with one of:
- `--home <path>` flag on any command
- `A2A_FAMILIES_HOME` environment variable

```
~/.a2a-families/
├── index.json                    # Quick lookup index
├── fam-{short_id}.json           # One per Family
├── keys/
│   ├── fam-{short_id}.pem        # Ed25519 private key (chmod 600)
│   └── fam-{short_id}.pub.pem    # Public key
├── f2f/
│   └── inbox-{short_id}.jsonl    # F2F messages received
├── users/                        # v2.1.3
│   ├── users.json                # {username -> UserAccount}
│   ├── current_session           # CLI session token
│   └── sessions/{token}.json     # Active AuthSessions
└── audit.jsonl                   # v2.1.3 — append-only audit log
```

## Commands

### Discovery

| Command | Description |
|---|---|
| `list [--include-archived\|--active-only] [--format json]` | List all families |
| `show <family> [--format json]` | Show family details |
| `members <family> [--format json]` | List members |
| `stats [<family>] [--format json]` | Global or per-family stats |

### Lifecycle

| Command | Description |
|---|---|
| `create --name <n> --creator-pohp <tok> [--sentinel-name <n>] [--description <d>]` | Create new family |
| `archive <family>` | Archive (deactivate, keep data) |
| `revive <family>` | Revive archived family |
| `delete <family> --confirm [--keep-keys]` | Permanently delete |

### Membership (Trinity: Sentinel 1 + Artisan N + Mentor N)

| Command | Description |
|---|---|
| `add-member <family> --name <n> --role sentinel\|artisan\|mentor [--capabilities csv]` | Add member |
| `remove-member <family> <member>` | Remove (refuses last Sentinel) |
| `set-sentinel <family> <member>` | Rotate Sentinel (old → artisan) |

### Cryptography (Ed25519, JWS-compatible)

| Command | Description |
|---|---|
| `sign <family> --message <msg> [--format json]` | Sign as Family |
| `verify <family> --message <msg> --signature <sig>` | Verify (exit 0=valid, 2=invalid) |
| `pubkey <family> [--format json]` | Print public key |

### Lineage (Generational Upgrade)

| Command | Description |
|---|---|
| `upgrade <family> [--new-name <n>] [--new-sentinel <m>] [--force]` | v_n → v_{n+1} |
| `lineage <family>` | Print lineage history |

### F2F (Family-to-Family Messaging)

| Command | Description |
|---|---|
| `f2f send <from> <to> --message <msg>` | Sign + send |
| `f2f inbox <family> [--no-verify] [--clear] [--format json]` | Read inbox |
| `f2f clear <family>` | Clear inbox |

### Import/Export

| Command | Description |
|---|---|
| `export <family> --output <path>` | Export (includes pub key, never private) |
| `import --input <path> [--force]` | Import (verify-only unless key re-created) |

### User / Auth (v2.1.3)

| Command | Description |
|---|---|
| `user register --username X --password Y` | Register new user (scrypt hash) |
| `user login --username X --password Y` | Login (1hr session, auto-saved) |
| `user logout` | Revoke current session |
| `user whoami` | Show current user + family roles |
| `user sessions` | List active sessions on this machine |
| `user users` | List all registered users |
| `user grant <family> --username X --role R` | Grant role (admin only) |
| `user audit [--limit N]` | Show audit log |

**Roles**: signer (sign/spawn/f2f) < operator < admin (upgrade/grant/delete). Family creator auto-admin.

## Family Identifiers

Commands accept any of:
- Full DID: `did:a2a:family:7f3a2b9c4d5e6f70`
- Short ID: `7f3a2b9c4d5e6f70`
- Exact name: `Research-Core`
- Unique name prefix: `Research`

## Example Workflow

```powershell
# 1. Create two families
python -m family create --name "Research-Core" --creator-pohp "0xPoHPabc"
python -m family create --name "QA-Family" --creator-pohp "0xPoHPxyz"

# 2. Build the team
python -m family add-member Research-Core --name "CodeArtisan-1" --role artisan --capabilities python,review
python -m family add-member Research-Core --name "Mentor-Ethics" --role mentor --capabilities ethics

# 3. Sign and send a message
python -m family sign Research-Core --message "proposal #42 ready" --format json

# 4. Talk to another family
python -m family f2f send Research-Core QA-Family --message "please review proposal #42"
python -m family f2f inbox QA-Family

# 5. Generational upgrade
python -m family upgrade Research-Core --new-name "Research-Core v2"
python -m family lineage Research-Core

# 6. Export for backup
python -m family export Research-Core --output ./backup.json
```

## Trinity Roles

| Role | Count | Responsibilities |
|---|---|---|
| **Sentinel** | exactly 1 | External interface, family key bearer, F2F signing, ACL |
| **Artisan** | N | Internal workers (code, wiki, test, research, ...) |
| **Mentor** | N | Educators, lineage keepers, v_n → v_{n+1} spec decisions |

## Cryptography

- **Algorithm**: Ed25519 (RFC 8032)
- **Encoding**: base64url (RFC 4648 §5, no padding) — JWS-compatible
- **Key format**: PKCS8 PEM (private), SPKI PEM (public)
- **Reuse**: Imports `a2a.protocol.generate_ed25519_keypair` from v2.0 P0-1
- **Tamper detection**: `verify` returns exit code 2 on signature mismatch

## Limitations (Pilot Scope)

- **No live runtime control**: CLI operates on state files only, not running agents
- **No key rotation command**: Once generated, Family key is immutable (planned: v0.2)
- **No multi-machine sync**: Use `export`/`import` for portability (private key stays local)
- **F2F is local-only**: Messages land in recipient's inbox file on the same machine
- **No MACI / Semaphore integration yet**: Pilot focuses on Family lifecycle + crypto + F2F

## Migration Path (v2.2+)

The CLI is designed to add a server backend without breaking commands:
1. `family/server.py` (FastAPI on `127.0.0.1`)
2. CLI gains `--server http://localhost:8000` flag
3. Same commands, backend switches from file I/O to HTTP
4. JSON state files remain the source of truth

## See Also

- `obsidian-vault/01-Layers/L0 - 에이전트 가족 레이어.md` — full L0 design
- `obsidian-vault/04-Pipelines/Pipeline 5 - 가족 세대교체.md` — upgrade ritual
- `../a2a/protocol.py` — JWS signing primitives (reused)
