# Validation record

## Local review

Executed on Windows with Python **3.12.10**. Tests operate on synthetic fixtures and temporary files; no live Wazuh, TheHive or Cortex instance is involved.

| Check | Observed result |
| --- | --- |
| Original unittest baseline, before refactor | 13 passed |
| Updated pytest suite | 79 passed |
| Black 25.1.0 formatting check | Passed |
| Pyflakes 3.2.0 static checks | Passed |
| pip dependency consistency | No broken requirements found |
| Both documented CLI scenarios | Exit 0; parseable previews; severity 3 |
| XML example | Well-formed XML only |
| Relative documentation links | Checked by pytest |

Pytest 8.3.5 and the stated quality-tool versions were already installed in the available Python environment. A fresh development dependency download could not be tested locally because outbound command-line network access is restricted. CI installs the pinned direct tools into fresh Python 3.10 and 3.12 environments. Its status is available from the [workflow](https://github.com/mimos123/TheHive-Wazuh-Cortex-SOC/actions/workflows/tests.yml); a configured matrix is not itself evidence of a passing run.

## What the tests cover

Original severity mapping, timestamp conversion, missing fields, IP extraction and deduplication; strict boolean/float/string level rejection; malformed objects and IDs; timezones and subsecond precision; IPv6 canonicalization; deterministic, nonmutating output; exclusion of raw logs; account context; both executable CLI examples; bad encodings, duplicate JSON keys, non-finite numbers, deep nesting, oversized inputs and missing files; synthetic address ranges and documentation links.

## Boundaries

No detection accuracy, load testing, live rule evaluation, API compatibility, Cortex execution or response/rollback is established by these tests. No screenshots or production metrics were generated. A subsequently supplied original Compose file passed `docker compose config --quiet` with its example environment file; this checks configuration syntax and interpolation only. A later read-only check of the owner's running lab returned HTTP 200 from the local TheHive and Cortex status APIs, identifying versions 5.8.1 and 4.1.0. The owner's Wazuh manager output listed both endpoints as active. These checks do not verify the integration or detection workflow, or the separate public Compose configuration.
