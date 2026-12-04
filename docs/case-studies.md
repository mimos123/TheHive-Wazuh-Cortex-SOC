# Two SOC case studies

The observations below are **reported in the supplied portfolio notes**. The original report, screenshots and live stack were not available for independent verification during this modernization. Counts and thresholds are retained as reported, not newly measured results.

## Case 1 — Failed SSH logins against an internal service

**Objective:** Detect repeated failed logins between isolated lab endpoints and carry the alert into a case-management workflow.

**Source:** `ws-042` → **Target:** `srv-db01` → **Service:** SSH → **Simulated account:** `dbadmin`.

### Observations

- The controlled test generated ten failed logins.
- Individual authentication failures appeared through Wazuh (rule `5760`, level 5).
- Correlation rule `5763` triggered after **eight** matching failures from the same source IP in a **120-second** period. The report records one correlation alert in that burst.
- TheHive received a **HIGH** alert with four observables, linked to a Wazuh source reference. Actual private addresses and source references are intentionally omitted from this public portfolio.
- Analyst investigation considered benign alternatives such as password typos or a stale service-account credential.
- Cortex initially failed to start an analyzer due to unavailable Docker runtime connectivity; restarting the Cortex service restored access, and the rerun was reported successful. The analyzer's final report is not archived.
- The lab's temporary firewall response was approved by the analyst, verified and later rolled back according to the student's confirmation; the original before/after firewall output is not included in the available report.

### Key lesson

Automating a block solely on a threshold can interrupt legitimate access. Validate the source and asset role, document rationale and ensure reversibility.

## Case 2 — Newly created privileged Linux account

**Objective:** Detect an account created and then placed into a privileged group.

**Target:** `srv-db01` → **Synthetic account:** `svc-backup`.

### Observations

- The exercise added a local user and granted membership in the Linux `sudo` group.
- A custom correlation rule **`100100`**, level **12**, matched local account creation (`5902`) followed by group modification (`2961`) within **300 seconds** and the same log location.
- Wazuh file-integrity monitoring showed changes under `/etc/passwd` and `/etc/group` (rule `550`, level 7).
- The case was assessed as true positive *for the simulated account/group change*, not proof of malicious use.
- Proposed actions: verify authorization/change records, investigate who created the user and restrict permissions only if the change was unauthorized. No live automated containment was performed for this scenario.

### Important limitation

The documented custom rule did **not** ensure the creation and privilege change belonged to the same username, and the excerpt has no explicit sudo-group predicate. Activity affecting different accounts or nonprivileged groups could be misclassified. A production-ready rule would require identity/group matching and independent validation. A conceptual example is in [`examples/wazuh_local_rule_100100.xml.example`](../examples/wazuh_local_rule_100100.xml.example); **it is not a tested drop-in rule**. See the [rule validation matrix](wazuh-rules.md).

## Investigation and response workflow

This checklist formalizes the reported exercise as a portfolio improvement. It is not an automated responder.

1. **Triage:** verify alert time, asset identity, source reference and event completeness. Link duplicate alerts to an existing case where appropriate.
2. **Corroborate:** review surrounding authentication/account events, successful logins, FIM changes and the actual account/group fields. A failed login alone does not establish compromise.
3. **Assess:** check approved changes, service-account retries, password typos and administrator activity. Record evidence for both malicious and benign explanations.
4. **Enrich:** analyze only appropriate observables with an approved analyzer. Private lab IP reputation is generally not useful; do not send private context to public services.
5. **Decide:** document impact, confidence and authorization. Keep the privilege-change scenario in investigation unless unauthorized access is established.
6. **Respond:** if justified in an authorized isolated environment, record the scope, approver, rollback plan and time limit before containment. Preserve a recovery access path.
7. **Verify and close:** capture before/after state, confirm rollback and endpoint health, record residual risk and improve the detection. Missing evidence must remain explicit.
