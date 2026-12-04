# Reproduction guide

## Verified scope: offline Python utility

Use the exact runtime and development commands in the [README](../README.md). Runtime requires Python 3.10+ only. The two example JSON documents are synthetic and need no service credentials.

For repeatable development, create a virtual environment and install `requirements-dev.txt`. Direct tool versions are pinned; transitive dependencies are resolved by pip, so this is not a complete cross-platform lock file. Run `pip check`, pytest, Black and Pyflakes before publishing changes.

## Original SOC stack: unavailable

There are **no Docker Compose manifests, Dockerfiles or deployment scripts** in the supplied project. Docker Compose v5.1.4 was found on the review machine; no `docker compose config` or live deployment validation could be performed because there is no manifest. Daemon health and service availability are not claimed.

The original notes mention an instructor-provided `tp5-lab.zip`; it is not in this project's extracted source. A different lab archive must not be substituted without verifying its provenance and compatibility.

To reproduce the full environment:

1. Obtain authorized original sources, or build and label a separate independent stack from official documentation.
2. Record exact image versions/digests, service dependencies, storage, certificates and required resources.
3. Keep credentials outside Git, restrict networking and use disposable endpoints.
4. Verify agent registration, log ingestion, timestamps and decoder fields.
5. Run positive and negative rule tests, including unrelated users and hosts.
6. Validate delivery to a dedicated TheHive test organization, including reference collisions, errors and retries.
7. Validate Cortex analyzer execution without disclosing private observables.
8. Record analyst approval, scoped containment, rollback and post-rollback health.
9. Publish only sanitized evidence with permission.

## Upstream references

These current guides are starting points, not proof of compatibility with the reported historical versions:

- [Wazuh Docker deployment](https://documentation.wazuh.com/current/deployment-options/docker/index.html)
- [Wazuh rule syntax](https://documentation.wazuh.com/current/user-manual/ruleset/ruleset-xml-syntax/rules.html)
- [TheHive documentation](https://docs.strangebee.com/thehive/)
- [Cortex documentation](https://docs.strangebee.com/cortex/)
