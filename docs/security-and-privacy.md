# Security and privacy

## Reviewed publication scope

The project contains Python source/tests, workflow/configuration text, portfolio documentation, two synthetic event fixtures and an educational XML excerpt. It contains no original handouts, raw screenshots, captures, databases, incident exports or deployment archives.

Examples use documentation addresses and lab aliases. No credential values were found in the reviewed source. A pattern scan and inventory review supplement manual review; these are not a guarantee that arbitrary future input is sanitized.

## Code boundaries

The utility reads one local JSON file and prints a preview. There are no HTTP calls, credentials, subprocesses in application code, shell commands or firewall operations. CLI file input is limited to 1 MiB. Duplicate keys and non-finite values are rejected. Errors do not echo file paths or source records.

The preview omits unknown fields and raw logs, but retains selected titles, IDs, account names and valid IPs. **Do not treat it as a privacy scrubber.** It cannot establish that an event is authentic or synthetic. Repository examples are synthetic by construction.

`.gitignore` excludes environments, keys, local secret directories, logs, captures, archives, runtime volumes and generated artifacts. Ignore rules do not protect already tracked files; always review the staged diff.

CI uses read-only repository permissions, no secrets, a time limit and ordinary push/pull-request events. It does not deploy services or execute response actions.

## Before adding evidence or integrations

Review metadata as well as visible screenshot content. Remove university/customer infrastructure details and obtain permission for third-party material. Use separate test-service identities, verified TLS, restricted network access and revocable credentials. Never expose a Docker socket as a quick analyzer fix.

Require explicit approval for external observable enrichment and high-impact containment. Document failure handling, audit records, rollback and post-response health.
