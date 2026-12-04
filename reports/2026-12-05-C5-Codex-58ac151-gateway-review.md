# C5 Codex gateway independent static review — 2026-12-05
Development: development/codex-ai-gateway @ 58ac15137fa12489c6e5aa801f0342c3610d30d7. GLM unchanged @ 51fde7a0009908ce09ba416e2bf492981c486b8b. Audit parent checked b6f9daaf3a6729fe953af3ccc2ac7c069dd0882d. New Codex scope; not a repeat of GLM R7.
Read latest commit diff, routing.py, AI-GATEWAY-01/02.md, C5 rules, file ownership and audit README. Partial static review, not full historical or contract audit. No repository code executed.
## Findings
P1 integration risks / acceptance gaps (not confirmed production incidents):
- C01 admission.py: AdmissionController uses process-local Lock and dictionary; multiple instances do not share the three-agent ceiling. Integrate atomic cross-process admission, lease recovery and fencing.
- C02 routing.py failover: pure function permits repeated selection from same prior decision and failure; dispatch must consume authoritative failure receipt once and atomically persist attempts, reconcile unknown outcomes.
- C03 routing.py RoutingOffer.budget_eligible: snapshot boolean and quote are not atomic reservation. Connect existing Core ledger, reservation, settlement, release and reconciliation; no duplicate balance.
- C04 project_context.py / agent_routing.py: caller-supplied ProjectAccess and allow_external require trusted service boundary, evidence retrieval and dispatch reauthorization. No actual exploit established.
- C05 agent_routing.py / routing.py: route scope lacks explicit task ID/revision; execution ID and payload digest need authoritative binding to task, actor and permissions.
- C06 admission.py: declared write scopes and repository ID are not executor enforcement. Verify canonical repository identity, actual worktree, symlinks, sandbox and final diff.
P2:
- C07 project_context.py: exact references only; natural-language extraction explicitly pending. Add trusted extraction and ambiguity handling.
- C08 routing.py: numeric annotations do not enforce integer types; reject bool, fractional and nonfinite token/price/score inputs at boundary.
- C09 routing.py: default local means external denied unless allowed; once allowed ranking does not prioritize local. Clarify intended policy with original contract, not an established conflict.
- C10 independent review execution and evidence binding pending; retain original cross-review responsibility.
## Evidence
Developer AI-GATEWAY-02 reports 32 synthetic tests passing (11 routing, 13 context, 2 agent routing, 6 admission); not independently executed. Real DB, HTTP/SSE, actual model API, cost, Codex Worker, cross-process recovery, independent acceptance and production NOT_RUN. 678-style full gateway/UI not established. A0 12-item independent acceptance not reassessed here. No P0 confirmed in reviewed scope; no global safety assertion. Existing C5 300 CNY budget / 240 warning retained; actual spend unknown. Continue isolated authorized work; no new management gates, no live services, no acceptance closure. GLM R7 findings not repeated.