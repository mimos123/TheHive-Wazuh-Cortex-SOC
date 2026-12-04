# Wazuh rule analysis

The IDs and thresholds below are inherited from the supplied notes. Their behavior has **not** been validated in a running Wazuh manager during this review. Rule semantics and decoder fields must be checked against the deployed version.

| Rule | Role reported in the notes |
| --- | --- |
| 5760, level 5 | Individual SSH authentication failure |
| 5763 | Correlated repeated SSH failures; reported frequency eight within 120 seconds |
| 5902 | Local account creation |
| 2961 | Account/group modification |
| 100100, level 12 | Custom account-creation / group-change correlation within 300 seconds |
| 550, level 7 | File-integrity changes to account files |

## Preserved educational excerpt

[Rule 100100](../examples/wazuh_local_rule_100100.xml.example) is preserved as supplied and remains named `.xml.example`. It references current rule 2961 via `if_sid`, prior rule 5902 via `if_matched_sid`, a 300-second timeframe and `same_location`.

A well-formed XML document is not necessarily a valid or effective Wazuh rule. Review frequency requirements and actual decoded fields with the deployed rules engine. The excerpt has no explicit frequency attribute and was not logtested here.

## Detection gaps

- `same_location` binds a log location, not an account identity. Different users can be incorrectly associated.
- There is no explicit `sudo` group predicate. A generic group modification is not sufficient evidence of privilege escalation.
- Agent/host isolation and event ordering must be tested. Do not assume a filename identifies one host.
- A rule match proves a pattern occurred, not that it was unauthorized.
- FIM on `/etc/passwd` or `/etc/group` corroborates a file change, not the actor's intent.

## Required live validation matrix

Use an isolated manager and `wazuh-logtest` with authorized or synthetic logs. Verify decoder output before selecting identity/group predicates.

| Test | Expected analytical outcome |
| --- | --- |
| Same account created, then added to sudo on same host inside window | Eligible suspicious change |
| Different accounts or different hosts | Must not correlate |
| Nonprivileged group update | Must not claim privilege escalation |
| Group change outside 300 seconds or reversed sequence | Must not meet the intended sequence |
| Existing authorized admin change | Triage against change records; avoid automatic containment |
| Missing username, group or timestamps | Surface insufficient context |

These are **proposed acceptance criteria**, not passing results. No replacement rule is presented as validated.

Reference: [Wazuh rule syntax](https://documentation.wazuh.com/current/user-manual/ruleset/ruleset-xml-syntax/rules.html).
