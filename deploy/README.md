# Experimental endpoint foundation

This independently written Compose file defines only two isolated Ubuntu training endpoints, `ws-042` and `srv-db01`. It is an **incomplete deployment**, not a functioning Wazuh–TheHive–Cortex lab. No Wazuh manager, dashboard, indexer, agents, TheHive, Cortex, Elasticsearch, alert connector, responder or end-to-end detection is included yet.

No original instructor files are redistributed. Both endpoints use the same Dockerfile, with SSH password authentication and root login disabled. No SSH keys or credentials are included, no host ports are published, the network is internal, and there are no privileged containers, Docker socket mounts or additional Linux capabilities. `labuser` is locked. The containers do not provide a ready-made SSH brute-force scenario; a separate, deliberately configured test account and authorized test procedure would be required.

## Validation and limitations

Compose syntax can be checked without running containers:

```bash
docker compose --env-file .env.example config --quiet
```

Live build and startup have not been tested: the review environment cannot access the Docker Engine. Ubuntu image tags and apt packages are not pinned by digest, so builds are not fully reproducible. The internal network prevents normal outbound communications once running. Wazuh agents are not installed and the lab cannot ingest endpoint events yet.

To complete this deployment, independently implement and test the SIEM and SOAR services using version-specific upstream configuration, secure service credentials and TLS, add a tested connector, and decide explicitly how to isolate any analyzer runner. The original lab has default credentials, privileged Cortex and a responder that bypasses TLS verification; those settings have not been copied. Keep active response disabled until authorization and rollback are tested. See [the original configuration review](../docs/lab-reproduction.md).
