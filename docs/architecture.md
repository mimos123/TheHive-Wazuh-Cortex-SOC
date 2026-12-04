# Architecture and trust boundaries

The README diagram describes the **reported academic workflow**, not a reconstructed Docker network. The supplied notes describe containerized Ubuntu endpoints `ws-042` and `srv-db01`, Wazuh collection/correlation, TheHive cases, Cortex analysis and analyst-approved reversible response.

Elasticsearch is listed in the background, but its exact consumers, version and configuration are not recoverable from the supplied files. Wazuh's storage/dashboard role and TheHive/Cortex backing services must be verified against authorized deployment sources; they should not be inferred from this logical diagram.

## Reported SOC data flow

1. A controlled SSH or local account-change action generates endpoint events.
2. Wazuh collects, decodes and correlates the events.
3. The reported lab integration forwards selected alerts to TheHive.
4. An analyst qualifies the alert, records a timeline and opens or links a case.
5. Cortex analyzes approved observables. The supplied notes report a Docker runner failure and recovery; the successful final analyzer output is absent.
6. The analyst decides whether containment is justified, records approval, executes a narrowly scoped reversible action and verifies rollback.

## Runnable portfolio data flow

```mermaid
flowchart LR
    J["Synthetic JSON file"] --> L["cli.py: bounded strict JSON reader"]
    L --> V["validation.py: field validation"]
    V --> P["alerts.py: deterministic preview"]
    P --> O["stdout: JSON preview"]
    L --> E["stderr: structured error"]
```

`scripts/preview_thehive_alert.py` resolves the local source directory and delegates to `cli.main`. `build_preview` is an importable pure transformation and does not modify its input. There is no HTTP client, event collector, detection engine, case database or active response.

## Trust boundaries

Treat endpoint logs as untrusted. The preview validates shape, not authenticity or authorization. Its required ID supports a stable reference, but there is no persistent deduplication store.

Do not expose a future service stack without authenticated, encrypted, restricted access. Separate service identities from analysts. Docker runtime access can grant extensive host control; the reported runner recovery is not a recommendation to expose a Docker socket or disable TLS. Keep analyzers isolated and require approval before external enrichment discloses observables.
