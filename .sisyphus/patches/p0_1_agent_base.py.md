# P0-1 Patcher: agent_base.py

```python
import re

PATH = r'C:\Users\Admin\Documents\autoresearch\agent-ecosystem\a2a\agent_base.py'

with open(PATH, 'r', encoding='utf-8') as f:
    content = f.read()

if 'generate_ed25519_keypair' in content:
    print('ALREADY_PATCHED')
    raise SystemExit(0)

# 1. Update import line to include signing utilities
# Find existing import block
old_import = 'AgentCard, A2AMessage, MessageType,'
new_import = 'AgentCard, A2AMessage, MessageType,'
# Actually we need a separate import line for signing functions
old_marker = 'AgentCard, A2AMessage, MessageType,'
assert old_marker in content, f'Import marker not found'

# Add signing imports after the protocol import block
# Find the end of the existing import (look for the closing paren or next statement)
# The import is: from a2a.protocol import (
#     AgentCard, A2AMessage, MessageType,
#     SpacetimeAnchor, generate_did,
# )
pattern = r'(from a2a\.protocol import \([^)]+\))'
m = re.search(pattern, content)
assert m, 'Could not find protocol import block'
import_block = m.group(1)
# Add new import after it
new_block = import_block + '\n# v2.0.0 P0-1: Signed Agent Cards\nfrom a2a.protocol import (\n    generate_ed25519_keypair, sign_agent_card, verify_agent_card,\n)'
content = content.replace(import_block, new_block, 1)

# 2. Find AgentCard construction and add signing after it
# Original block:
#         self.card = AgentCard(
#             did=self.did,
#             name=name,
#             description=description,
#             capabilities=capabilities,
#             layer_tags=layer_tags,
#             metadata={"fingerprint": ""},
#         )
#         self.card.metadata["fingerprint"] = self.card.fingerprint()

old_card_block = '''        self.card = AgentCard(
            did=self.did,
            name=name,
            description=description,
            capabilities=capabilities,
            layer_tags=layer_tags,
            metadata={"fingerprint": ""},
        )
        self.card.metadata["fingerprint"] = self.card.fingerprint()'''

new_card_block = '''        self.card = AgentCard(
            did=self.did,
            name=name,
            description=description,
            capabilities=capabilities,
            layer_tags=layer_tags,
            metadata={"fingerprint": ""},
        )
        self.card.metadata["fingerprint"] = self.card.fingerprint()

        # v2.0.0 P0-1: Generate Ed25519 keypair and sign Agent Card
        self._private_key, self._public_key = generate_ed25519_keypair()
        sign_agent_card(self.card, self._private_key, issuer_did="", expires_in_hours=24)
        self._card_valid = verify_agent_card(self.card)'''

assert old_card_block in content, 'Could not find AgentCard construction block'
content = content.replace(old_card_block, new_card_block, 1)

# 3. Add a verify method to the class for external checks
# Find the _register_handlers call and add a verify method before it
register_marker = '        # Register default message handlers'
verify_method = '''    def verify_card(self, trust_roots=None) -> bool:
        """Verify this agent's signed card (v2.0.0 P0-1)."""
        return verify_agent_card(self.card, trust_roots)

    def get_did_document(self) -> dict:
        """Return W3C DID Document for this agent."""
        return self.card.metadata.get("did_document", {})

'''
content = content.replace(register_marker, verify_method + register_marker, 1)

with open(PATH, 'w', encoding='utf-8') as f:
    f.write(content)

print(f'OK: agent_base.py patched')
print(f'  Length: {len(content)} chars')
print(f'  has signing import: {"generate_ed25519_keypair" in content}')
print(f'  has auto-sign: {"sign_agent_card(self.card" in content}')
print(f'  has verify_card: {"def verify_card" in content}')
print(f'  has get_did_document: {"def get_did_document" in content}')
```
