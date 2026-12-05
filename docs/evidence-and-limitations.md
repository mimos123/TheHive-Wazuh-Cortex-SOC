# Evidence and limitations

## Provenance

The initial source was a 16-file portfolio ZIP and the project owner's description. The owner subsequently supplied the original lab configuration archive for local inspection. The student report and screenshots are **not included and were not independently inspected**.

| Claim | Available support | Public claim boundary |
| --- | --- | --- |
| Lab completed with Wazuh / TheHive / Cortex | Owner's account and supplied documentation | Reported academic experience |
| Ten SSH failures; rule 5763; eight events / 120 s | Supplied case-study notes | Not rerun; not an upstream default guarantee |
| TheHive HIGH alert with four observables | Description in supplied notes | No retained payload or delivery trace |
| Cortex runner recovery and success | Supplied notes; final report absent | No independently verified successful analyzer run |
| Temporary containment and rollback | Reported completion | No before/after firewall evidence |
| Privilege rule 100100 and FIM events | Supplied notes plus reconstructed XML example | No live Wazuh validation |
| Offline preview behavior | Source, fixtures, executable tests | Validated locally; see validation record |

No detection precision, recall, response-time improvement or production reliability is claimed.

## Preservation and publication

The original ZIP and private extracted files remain local. A credential-sanitized copy of the deployment configuration is included under `deploy/full-lab/`, with the owner's stated permission. Instructor handouts are not included. Existing third-party notices are retained.

The synthetic examples use documentation-only IPv4 addresses; hostnames are retained lab aliases from the project brief. They are not inventory records for a university or employer.

## Screenshots

No actual screenshots are available in this repository. A later evidence update should include genuine redacted images of agent health, correlated alerts, TheHive case context, Cortex output and response rollback. Captions should record the scenario and what the image proves. Never label a generated illustration or synthetic preview as a live incident screenshot.

## Missing components

The original Compose, connector, endpoint scripts and responder were supplied after the initial audit; a sanitized copy is included. Image digests, raw source events, analyzer reports and rollback proof remain unavailable. No live systems were called by the offline Python utility. The rule example is educational, not a tested drop-in deployment artifact.
