# Experimental endpoint foundation

This independently written Compose file defines only two isolated Ubuntu training endpoints, `ws-042` and `srv-db01`. It is an **incomplete deployment**, not a functioning Wazuh–TheHive–Cortex lab. No Wazuh manager, dashboard, indexer, agents, TheHive, Cortex, Elasticsearch, registered alert connector, responder or end-to-end detection is included yet.

This endpoint-only foundation contains no original instructor files. Both endpoints use the same Dockerfile, with SSH password authentication and root login disabled. No SSH keys or credentials are included, no host ports are published, the network is internal, and there are no privileged containers, Docker socket mounts or additional Linux capabilities. `labuser` is locked. The containers do not provide a ready-made SSH brute-force scenario; a separate, deliberately configured test account and authorized test procedure would be required. The separate [original full lab copy](full-lab/README.md) has different behavior and security limitations.

## Validation and limitations

Compose syntax can be checked without running containers:

```bash
docker compose --env-file .env.example config --quiet
```

Live build and startup have not been tested: the review environment cannot access the Docker Engine. Ubuntu image tags and apt packages are not pinned by digest, so builds are not fully reproducible. The internal network prevents normal outbound communications once running. Wazuh agents are not installed and the lab cannot ingest endpoint events yet.

To complete this deployment, independently implement and test the SIEM and SOAR services using version-specific upstream configuration, secure service credentials and TLS, add a tested connector, and decide explicitly how to isolate any analyzer runner. The original lab has default credentials, privileged Cortex and a responder that bypasses TLS verification; those settings have not been copied. Keep active response disabled until authorization and rollback are tested. See [the original configuration review](../docs/lab-reproduction.md).

## Experimental forwarding client

`wazuh/forward_alert.py` is a separately maintained, explicitly invoked Python client. It uses a token file, requires HTTPS, verifies TLS using the system trust store or an explicitly supplied CA, refuses redirects, limits input size, and sends no raw log field. It is not installed in Wazuh or wired into Compose. Unit tests mock the network; its preview-derived payload, authentication, error handling and duplicate behavior have **not** been tested with a live TheHive instance. Do not configure it for real traffic until the version-specific API contract and isolated end-to-end delivery have been validated. It performs no containment.

Completing the stack requires accessible container tooling and image registries, Wazuh certificate and indexer-user initialization, authenticated Elasticsearch settings for TheHive and Cortex, endpoint agent installation and enrollment, a working Wazuh integration wrapper and service account, and a Cortex responder with explicit authorization and validated rollback. Those parts are not implemented in this repository yet.
