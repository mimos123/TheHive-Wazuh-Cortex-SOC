# Offline alert processing contract

## Input

One UTF-8 JSON object (optional BOM), at most **1 MiB**. JSON arrays, duplicate keys at any depth, NaN/Infinity, malformed encodings and excessive nesting are rejected by the CLI. This is not a streaming JSONL reader.

| Field | Contract |
| --- | --- |
| `id` | Required non-empty string, used unchanged after trimming as sourceRef |
| `timestamp` | Required ISO-8601 string with timezone; use extended timestamps such as `2026-11-30T21:47:48Z` |
| `rule` | Required object |
| `rule.id` | Non-empty string or nonnegative JSON integer |
| `rule.level` | JSON integer 0–16; booleans, floats and numeric strings rejected |
| `rule.description` | Optional string; missing/null defaults to Wazuh alert |
| `agent`, `data` | Optional objects; absent is allowed, supplied non-object is rejected |
| `agent.name` | Optional string; missing/null defaults to unknown |
| `data.dstuser` | Optional non-empty string when supplied; included as account context |
| `data.srcip`, `data.dstip` | Valid IPv4/IPv6 values become IP observables; invalid/missing/scoped addresses are omitted |

Display strings and string identifiers are limited to 512 characters and may not contain ASCII control characters. Unknown fields and `full_log` are deliberately omitted from output. This is **data minimization, not automatic redaction**: selected fields and valid IPs can still contain sensitive information. Use synthetic inputs.

## Output policy

| Wazuh level | Preview severity |
| --- | --- |
| 0–5 | 1 (low) |
| 6–9 | 2 (medium) |
| 10–14 | 3 (high) |
| 15–16 | 4 (critical) |

This mapping is a portfolio policy, not the original integration policy. Timestamp conversion uses integer epoch milliseconds. IPs are canonicalized and deduplicated within one event, retaining the first field's label. The input is not mutated, and repeated calls produce the same preview.

The preview includes `type`, `source`, `sourceRef`, `title`, `description`, `severity`, `date`, `tags` and `observables`. It is an educational schema, **not a certified TheHive API request**. The preserved source reference does not implement cross-event deduplication.

## Errors and logging

Success: JSON on stdout, empty stderr, status 0. Input/output failures: empty stdout for input errors, one JSON error on stderr, status 1. Command-usage errors follow argparse and use status 2. Library validation raises `ValueError` with field-level diagnostics.

CLI errors use fixed codes (`input_io`, `invalid_input`, `output_io`) and messages. They do not echo raw records or input filenames. No file-based log retention or network telemetry exists.

## Future integration gate

Before adding a connector, agree on a version-specific API contract and test authentication, TLS verification, field mappings, retry/backoff, rate limits, unique references, permission boundaries and audit records in an isolated instance. Keep tokens outside Git. External analysis and containment need separate explicit approval paths. No connector or REST API is implemented here.
