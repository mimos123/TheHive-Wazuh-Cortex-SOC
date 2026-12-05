# Original lab configuration and reproduction

## Scope and provenance

The original `tp5-lab.zip` was supplied by the project owner after the initial audit. It contains the original Compose file, Wazuh configuration and rules, TheHive connector, Cortex responder and endpoint scripts. The owner's later permission allows a sanitized copy in [deploy/full-lab](../deploy/full-lab/README.md). The original ZIP and the ignored `private/tp5-lab/` copy remain unchanged.

## What the archive configures

- Wazuh manager, indexer and dashboard 4.14.9, plus a certificate generator.
- TheHive 5.8.1, Cortex 4.1.0, Elasticsearch 8.19.23 and Mailpit.
- Two Ubuntu endpoint images; the Dockerfile says Wazuh agents must be installed separately during the lab.
- A custom Wazuh-to-TheHive integration that sends alerts to TheHive, and a Cortex responder that requests a Wazuh firewall response.
- A custom privilege-change rule and a tuning rule for duplicate SSH alerts.

The supplied rule excerpt was checked against the original local rule. It does not enforce the same username or explicitly match the `sudo` group. The connector includes raw log content in its alert description and logs parts of unsuccessful API responses. Its stable source reference is not proof of successful deduplication or delivery.

## Validation and security findings

`docker compose --env-file .env.example config --quiet` passed against the supplied Compose file. This validates Compose syntax and variable interpolation only. During a later read-only check of the owner's running lab, local TheHive and Cortex status endpoints returned HTTP 200 and identified versions 5.8.1 and 4.1.0 respectively. The owner supplied `docker ps` output showing nine original lab containers running, including Wazuh manager, indexer and dashboard, Elasticsearch, Mailpit and both endpoints. Mailpit reported healthy; the other listed containers reported only that they were up. The owner's `agent_control -l` output reported `srv-db01` (001) and `ws-042` (002) active. The Docker engine denied access to the review session, so alert forwarding, analyzer execution and rollback could not be independently verified.

The supplied configuration is intended for an isolated training lab, not production. It includes fixed training credentials and a fixed application secret; Elasticsearch security is disabled; Cortex runs privileged with Docker-in-Docker; an endpoint has `NET_ADMIN`; and the responder disables TLS certificate verification. The container network has fixed addresses. The upstream lab scripts also perform account and firewall operations. Do not run it against production or expose it to untrusted networks.

Before reuse, generate unique credentials and application secrets, review every default including account and service credentials, use verified TLS, review container privileges and network isolation, and configure the connector using a dedicated limited-permission account. Treat any embedded passwords and example hashes as public training defaults rather than secrets suitable for reuse. These security changes have **not** been implemented or tested in the original archive.

## Local inspection

With an authorized local copy of the original archive, inspect it in a disposable environment. For configuration validation only, after extracting the original files and entering the extracted directory:

```bash
docker compose --env-file .env.example config --quiet
```

The command does not deploy the stack. Before attempting startup, review and replace the defaults and resolve the risks above. The archive alone does not document every account initialization, agent enrollment or analyzer setup step, so working end-to-end reproduction still requires live validation. Do not commit the original archive, private copy, generated `.env`, certificates, runtime volumes or raw logs.

The sanitized copy has its own [setup instructions](../deploy/full-lab/README.md) and remains untested end to end. The [separate new lab plan](docker-lab.md) links to vendor-supported starting points.
