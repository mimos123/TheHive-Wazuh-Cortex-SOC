# Initial audit and modernization record

## Scope and preservation

Reviewed every one of the **16 supplied files** before editing: README, CONTRIBUTING, .gitignore, the CI workflow, five documentation pages, three examples, the CLI script, two source modules and the unittest file. The extracted source had no Git metadata.

The original ZIP and extracted directory are preserved unchanged in the owner's Downloads directory (test execution added only ignored Python caches). Improvements live in a separate working directory. The original rule excerpt and both synthetic event fixtures are retained. Third-party handouts, other lab archives and private reports are not published.

## Baseline findings

| Area | Initial state | Action |
| --- | --- | --- |
| Tests | All 13 original unittest checks passed on Windows / Python 3.12.10 | Retained and added pytest regression coverage |
| Preview | Local mapping, timestamp normalization, severity policy, IP deduplication worked for the examples | Preserved semantics; added account context |
| Validation | `int()` accepted booleans, floats and numeric strings; IDs and display fields coerced arbitrary values | Strict field validation and tests |
| Optional objects | Supplied malformed agent/data objects silently became empty dictionaries | Reject malformed objects; allow absent ones |
| CLI | Unlimited reads; duplicate keys and non-finite JSON accepted; some bad inputs produced unhandled errors | 1 MiB limit, strict JSON loading, structured diagnostics |
| Documentation | Included specific screenshot and report claims, but no source screenshots/report were present | Label them as inherited notes, not independently verified evidence |
| Rules | Reconstructed XML lacked identity matching and explicit sudo-group match | Preserve excerpt; document limitations and necessary logtest matrix |
| Dependencies/CI | Standard-library runtime; no development requirements, linting or formatter configuration | Pin tested direct development tools and add quality gates |
| Deployment | No Compose, Dockerfiles, connector, analyzer or response scripts | Document missing prerequisites; do not invent an original stack |
| Security | No credential values found in supplied files; samples synthetic | Extend ignore rules, minimize output, review publication inventory |

## What the review does not establish

**Later update:** The owner subsequently supplied the original TP5 lab archive. Its Compose file, connector and responder were reviewed locally; see [lab reproduction](lab-reproduction.md). The baseline table records what was available at the time of the initial audit.

The original incident counts, versions, screenshot descriptions, Cortex success and firewall rollback were not reproduced. Passing Python tests demonstrate local data transformation only. XML well-formedness does not validate a Wazuh rule.

The repository was absent at the specified GitHub URL during the initial authenticated check. Shell Git could not reach GitHub; publication may use the authenticated GitHub UI, with remote content verified afterward.
