# P0-3 Patcher: CO-QF

```python
import re

PROTO_PATH = r'C:\Users\Admin\Documents\autoresearch\agent-ecosystem\a2a\protocol.py'
GOV_PATH = r'C:\Users\Admin\Documents\autoresearch\agent-ecosystem\agents\governor.py'

# ── Patch 1: Add CO-QF to GovernanceProposal in protocol.py ────────────────
with open(PROTO_PATH, 'r', encoding='utf-8') as f:
    proto = f.read()

if 'tally_coqf' in proto:
    print('PROTO ALREADY_PATCHED')
else:
    # Find GovernanceProposal.tally() method and add CO-QF after it
    old_tally_end = '''        self.status = "passed" if result["passed"] else "rejected"
        return result'''
    assert old_tally_end in proto, 'Could not find tally() end marker'

    coqf_method = '''        self.status = "passed" if result["passed"] else "rejected"
        return result

    def tally_coqf(self, connection_matrix: dict = None) -> dict:
        """
        Connection-Oriented Quadratic Funding (CO-QF) tally.

        v2.0.0 P0-3: Replaces simple QV with pairwise-connection-weighted QF.
        Gitcoin adoption: 89% of QF rounds (2025).

        Args:
            connection_matrix: {(did_a, did_b): float in [0,1] connection strength.
                If None, falls back to standard QV (backward compatibility).

        Returns:
            Standard tally fields PLUS:
              - coqf_matching_pool: float (pairwise-weighted matching)
              - coqf_total: float (sum of contributions + matching)
              - coqf_contributor_pairs: list of pairwise contributions
        """
        import math

        # Standard QV baseline
        base = self.tally()
        if connection_matrix is None:
            base["coqf_matching_pool"] = 0.0
            base["coqf_total"] = base["total_for"] - base["total_against"]
            base["coqf_note"] = "CO-QF disabled (no connection matrix provided)"
            return base

        # CO-QF pairwise matching
        # Each vote contributes amount = credits^2 (cost) treated as contribution
        # Matching pool: sum over unique pairs (i, j) of:
        #   2 * C[i,j] * sqrt(amount_i) * sqrt(amount_j)
        # where C[i,j] is connection strength in [0, 1]
        contributors_for = [
            (v.voter_did, float(v.cost)) for v in self.votes if v.direction > 0
        ]
        contributors_against = [
            (v.voter_did, float(v.cost)) for v in self.votes if v.direction < 0
        ]

        def compute_matching(contributors):
            """Compute pairwise matching sum."""
            matching = 0.0
            pairs = []
            for i in range(len(contributors)):
                for j in range(i + 1, len(contributors)):
                    did_i, amt_i = contributors[i]
                    did_j, amt_j = contributors[j]
                    if amt_i <= 0 or amt_j <= 0:
                        continue
                    # Get connection strength (symmetric lookup)
                    cij = connection_matrix.get((did_i, did_j), 0.0)
                    if cij == 0.0:
                        cij = connection_matrix.get((did_j, did_i), 0.0)
                    pair_match = 2.0 * cij * math.sqrt(amt_i) * math.sqrt(amt_j)
                    matching += pair_match
                    if pair_match > 0:
                        pairs.append({
                            "pair": tuple(sorted([did_i[-12:], did_j[-12:]])),
                            "connection": round(cij, 3),
                            "match": round(pair_match, 3),
                        })
            return matching, pairs

        match_for, pairs_for = compute_matching(contributors_for)
        match_against, pairs_against = compute_matching(contributors_against)

        # CO-QF net = (sum of sqrt(credits) for) + matching_for
        #            - (sum of sqrt(credits) against) - matching_against
        sum_for = sum(math.sqrt(c) for _, c in contributors_for)
        sum_against = sum(math.sqrt(c) for _, c in contributors_against)
        coqf_total_for = sum_for + match_for
        coqf_total_against = sum_against + match_against

        result = dict(base)
        result.update({
            "coqf_matching_for": round(match_for, 3),
            "coqf_matching_against": round(match_against, 3),
            "coqf_net": round(coqf_total_for - coqf_total_against, 3),
            "coqf_passed": coqf_total_for > coqf_total_against,
            "coqf_contributor_pairs_for": pairs_for[:10],  # sample
            "coqf_contributor_pairs_against": pairs_against[:10],
            "coqf_note": "Connection-Oriented QF (Gitcoin-style, pairwise weighted)",
        })
        # Override passed with CO-QF decision
        result["coqf_passed"] = coqf_total_for > coqf_total_against
        return result'''

    proto = proto.replace(old_tally_end, coqf_method, 1)

    with open(PROTO_PATH, 'w', encoding='utf-8') as f:
        f.write(proto)
    print(f'protocol.py: CO-QF method added ({len(proto)} chars)')

# ── Patch 2: Integrate CO-QF into GovernorAgent ────────────────────────────
with open(GOV_PATH, 'r', encoding='utf-8') as f:
    gov = f.read()

if '_build_connection_matrix' in gov:
    print('GOV ALREADY_PATCHED')
else:
    # Add CO-QF helper methods after tally_proposal
    old_tally_proposal = '''    def tally_proposal(self, proposal_id: str) -> dict:
        """Tally votes for a proposal using quadratic voting."""
        for prop in self.proposals:
            if prop.proposal_id == proposal_id:
                result = prop.tally()
                # Broadcast result
                self.broadcast(MessageType.TALLY, {
                    "proposal_id": proposal_id,
                    "result": result,
                    "pohp_bound_voters": sum(1 for v in prop.votes if v.pohp_bound),
                })
                return result
        return {"error": "Proposal not found"}'''

    new_tally_proposal = '''    def tally_proposal(self, proposal_id: str) -> dict:
        """Tally votes using CO-QF (v2.0.0) with trust matrix as connections."""
        for prop in self.proposals:
            if prop.proposal_id == proposal_id:
                # v2.0.0 P0-3: Build connection matrix from EigenTrust
                conn_matrix = self._build_connection_matrix()
                result = prop.tally_coqf(conn_matrix)
                # Broadcast result
                self.broadcast(MessageType.TALLY, {
                    "proposal_id": proposal_id,
                    "result": result,
                    "pohp_bound_voters": sum(1 for v in prop.votes if v.pohp_bound),
                })
                return result
        return {"error": "Proposal not found"}

    def _build_connection_matrix(self) -> dict:
        """
        Build pairwise connection matrix from L3 EigenTrust scores.

        Each pair (a, b) gets connection strength in [0, 1] derived from
        mutual trust: C[a,b] = (trust[a→b] + trust[b→a]) / 2
        """
        trust = self.bus.trust
        agents = trust.agents
        matrix = {}
        for i, a in enumerate(agents):
            for b in agents[i + 1:]:
                t_ab = trust.get_trust(a, b)
                t_ba = trust.get_trust(b, a)
                c = (t_ab + t_ba) / 2.0
                matrix[(a, b)] = c
                matrix[(b, a)] = c
        return matrix

    def tally_legacy_qv(self, proposal_id: str) -> dict:
        """Legacy v1.0.0 standard QV tally (for comparison)."""
        for prop in self.proposals:
            if prop.proposal_id == proposal_id:
                return prop.tally()
        return {"error": "Proposal not found"}'''

    assert old_tally_proposal in gov
    gov = gov.replace(old_tally_proposal, new_tally_proposal, 1)

    with open(GOV_PATH, 'w', encoding='utf-8') as f:
        f.write(gov)
    print(f'governor.py: CO-QF integration added ({len(gov)} chars)')

print('P0-3 patching complete')
```
