# SOC Monitoring & Incident Response Lab
## Wazuh · TheHive · Cortex

[![Python quality and tests](https://github.com/mimos123/TheHive-Wazuh-Cortex-SOC/actions/workflows/tests.yml/badge.svg)](https://github.com/mimos123/TheHive-Wazuh-Cortex-SOC/actions/workflows/tests.yml)

A blue-team portfolio project tracing **SSH password guessing** and **suspicious Linux privilege changes** from endpoint events through SIEM correlation, case investigation, and analyst-approved response.

**Three deliverables:** documentation of my completed academic SOC lab, a credential-sanitized copy of its original Compose stack, and a reproducible **offline Python alert-preview utility** added for this portfolio. The utility is tested; the sanitized stack has not been revalidated end to end.

## Security problem and contributions

Authentication failures and account changes need context before they justify containment. This project demonstrates how an analyst can correlate events, investigate an alert, consider benign explanations, and record a reversible response.

In the academic lab, I worked on Wazuh endpoint monitoring, SSH alert investigation and TheHive forwarding, Cortex runner troubleshooting, a custom account-change correlation rule, and controlled response planning. The supplied notes report a temporary firewall block and rollback; raw proof is not available. These are academic experience claims, not new deployment test results.

For the portfolio, I hardened the supplied Python utility with explicit validation, bounded JSON parsing, structured errors, deterministic previews, regression tests, formatting, linting, and CI. It never sends alerts, calls Cortex, or changes endpoint state.

## Architecture

Logical workflow reported in the lab; this is **not a deployable manifest**.

```mermaid
flowchart LR
    WS["ws-042: Ubuntu source"] -->|Controlled SSH failures| SRV["srv-db01: Ubuntu target"]
    SRV -->|Authentication and account events; FIM| W["Wazuh: collection and correlation"]
    W --> V["SIEM investigation"]
    W -->|Reported lab integration| H["TheHive: alerts and cases"]
    H -->|Observable analysis| C["Cortex"]
    C --> A["Analyst: assess evidence"]
    A -->|Approved reversible response| SRV
```

The separate, runnable code path is: **synthetic JSON → validation → normalization → local JSON preview**. See [architecture](docs/architecture.md) and the [input/output contract](docs/alert-processing.md).

## Detection scenarios

| Scenario | Reported lab behavior | Investigation and caveats |
| --- | --- | --- |
| SSH brute force | Ten failed logins; rule `5763` reportedly correlated eight events within 120 seconds; TheHive HIGH alert with four observables | Check source, target, account, time window and legitimate retry activity. Cortex completion and temporary firewall rollback were reported; final analyzer and rollback evidence are absent. |
| Suspicious privilege change | Test account added to `sudo`; rule `100100` level 12 related account creation `5902` and group change `2961` within 300 seconds; FIM on account files | Validate authorization and the actor. The reconstructed rule does not enforce the same username or explicitly match the sudo group. It cannot establish malicious privilege escalation. |

Thresholds and rule IDs above come from the supplied notes, **not a fresh Wazuh execution or a statement of upstream defaults**. The synthetic SSH example yields two IP observables, not the four reported in the original alert.

Read the [case studies and investigation workflow](docs/case-studies.md) and [rule analysis](docs/wazuh-rules.md).

## Tools and provenance

| Component | Role | Status |
| --- | --- | --- |
| Wazuh 4.14.9 | Endpoint monitoring, SIEM, correlation | Version reported by the project owner and supplied notes |
| TheHive 5.8.1 | Alert and case management | Reported academic environment |
| Cortex 4.1.0 | Observable analysis | Reported academic environment; final analyzer output absent |
| Elasticsearch, Docker Compose, Ubuntu | Supporting lab infrastructure | Credential-sanitized lab configuration included; live deployment unverified |
| Python 3.10+, pytest, Black, Pyflakes | Offline preview and quality checks | Executable portfolio improvement; runtime uses only the standard library |

The original lab configuration is included with the owner's stated permission, with credentials removed. The original ZIP and private copy remain unchanged. See the [initial audit](docs/audit.md) and [evidence boundaries](docs/evidence-and-limitations.md).

## Run the offline demonstration

Install Python 3.10 or newer and Git, then:

```bash
git clone https://github.com/mimos123/TheHive-Wazuh-Cortex-SOC.git
cd TheHive-Wazuh-Cortex-SOC
python scripts/preview_thehive_alert.py examples/synthetic_wazuh_ssh_alert.json
python scripts/preview_thehive_alert.py examples/synthetic_wazuh_privilege_alert.json
```

No Docker, account, network connection or third-party runtime package is required after obtaining the files. On systems where Python is named `python3`, use that command instead.

The SSH fixture produces severity `3`, source reference `synthetic-ssh-0001`, and the documentation addresses `192.0.2.42` and `192.0.2.10`. The privilege fixture produces severity `3`, no IP observables, and account context `svc-backup`. These are **fixture transformations**, not detection performance measurements.

Output is one JSON preview on stdout. Invalid input exits with status 1 and a JSON diagnostic on stderr; command-usage errors use argparse's status 2. Success is silent on stderr. The preview resembles TheHive concepts but has **not been validated against a live API**.

## Development and tests

Create an isolated environment:

```bash
python -m venv .venv
```

Activate it with `source .venv/bin/activate` on Linux/macOS, or `.venv\Scripts\Activate.ps1` in PowerShell. If local policy prevents activation, call `.venv\Scripts\python.exe` directly.

```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pip check
python -m pytest -q
python -m black --check src scripts tests
python -m pyflakes src scripts tests
```

The original 13 unittest checks remain available without development dependencies:

```bash
python -m unittest discover -s tests -p test_alerts.py -v
```

[Validation results](docs/validation.md) record actual local runs and their limits. [GitHub Actions](.github/workflows/tests.yml) runs quality checks and examples on Python 3.10 and 3.12. It does not provision a SOC stack.

## Repository layout

```text
.github/workflows/tests.yml       CI: dependencies, lint, format, tests, CLI
docs/                            Audit, architecture, rules, cases and validation
examples/                        Two synthetic events and unvalidated rule excerpt
scripts/preview_thehive_alert.py  Offline command-line entry point
src/soc_portfolio/
    alerts.py                    Deterministic preview construction
    validation.py                Input field contracts
    cli.py                       Bounded JSON loading and structured errors
tests/                           Original checks plus pytest regression tests
.gitignore                       Secrets, logs, runtime data and generated files
pyproject.toml                   Test and formatter settings
requirements.txt                 No third-party runtime dependencies
requirements-dev.txt             Pinned direct development dependencies
```

## Screenshots

No genuine screenshots were supplied in the extracted project. None are fabricated or substituted with stock images. Before adding screenshots from a future authorized run, redact tokens, personal identifiers, internal addresses and university details; preserve captions and evidence provenance. See [evidence and limitations](docs/evidence-and-limitations.md).

## Deployment limitations and next steps

The original lab archive was supplied after the initial audit. A credential-sanitized copy of its **full training stack** is available in [deploy/full-lab](deploy/full-lab/README.md), including the connector, rules and responder. Its Compose model and credential setup have been checked, but the sanitized copy has **not** been started or tested end to end. It retains privileged containers, disabled Elasticsearch security and other training-only weaknesses; follow its isolation guidance. The separate [endpoint foundation](deploy/README.md) and experimental forwarding client remain available. See the [original stack review](docs/lab-reproduction.md).

Lessons from the work: an alert is not a confirmed incident; correlation must bind the same identity and asset; enrichment depends on runner health; containment needs authorization and rollback evidence.

Next improvements are to recover authorized deployment sources, validate identity-aware correlation with positive and negative logs, preserve sanitized analyzer/rollback evidence, and test a real connector with authentication, TLS, idempotency and retries. A REST API is unnecessary for this small offline utility and is not implemented.

See [security and privacy](docs/security-and-privacy.md) before contributing or using real event data.
