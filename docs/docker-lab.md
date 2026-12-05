# New Docker SOC lab: deployment plan

This is a **new lab plan**, separate from the original academic environment. It has not yet been deployed or integration-tested. The original Compose configuration, Wazuh-to-TheHive connector and response scripts were subsequently supplied; a credential-sanitized copy is now provided in [deploy/full-lab](../deploy/full-lab/README.md). See the [original stack review](lab-reproduction.md).

## Recommended starting points

Use the upstream projects and their full configuration files rather than copying a partial Compose file:

- [Wazuh single-node Docker deployment](https://documentation.wazuh.com/current/deployment-options/docker/wazuh-container.html) provides Wazuh manager, indexer and dashboard.
- [StrangeBee's TheHive and Cortex demo](https://docs.strangebee.com/resources/howto-vm-demo/) provides TheHive, Cortex and their supporting services. The demo is for testing; it includes a time-limited trial and may change to read-only after the trial. Review the current terms before use.

These are **two independent upstream stacks**, not a verified single Compose deployment. Their current versions may differ from the original lab. Record the checked-out revisions and image digests before using them; do not treat the moving upstream branches as a reproducible lock.

## Prerequisites and isolation

Use an isolated Linux host or VM with a working Docker Engine and Compose, sufficient CPU, RAM and disk as specified by both vendors, and no production data. On Windows, use a supported Docker Desktop/WSL 2 setup. The Wazuh indexer and the demo's search service both require suitable Linux virtual-memory settings. Follow the official system requirements for the version deployed.

Review **every published port** and bind or firewall access to the isolated lab before startup. The upstream configurations can conflict: Wazuh uses port 443 by default, and the StrangeBee configuration includes reverse-proxy services and other exposed ports. Resolve conflicts in local overrides according to each vendor's documentation. Neither stack should be directly exposed to the internet.

Upstream examples can contain default credentials and certificates. Change defaults following the vendor instructions, generate unique secrets locally, and keep `.env`, private keys, runtime data and certificates out of Git. Cortex analyzers may need Docker access; a Docker socket grants substantial control of the host. Only use it in a disposable, isolated environment after reviewing the upstream configuration.

## Deployment and verification sequence

1. Clone the Wazuh Docker repository at a chosen release and follow the official certificate generation, credentials and single-node setup instructions. Confirm manager, indexer and dashboard health.
2. Clone the StrangeBee Docker repository, record the exact commit, and follow its official demo initialization for the `testing` profile. Review its generated secrets, settings, ports and license terms before starting it. Confirm TheHive, Cortex and supporting services are healthy.
3. Resolve addressing and TLS for communication between the independently deployed stacks. Configure a dedicated TheHive organization and least-privilege service account. Do not copy credentials into this repository.
4. Configure TheHive-to-Cortex integration using version-matched official instructions and verify with a synthetic observable in an isolated analyzer. Do not send private IP addresses or sensitive data to external analyzers.
5. Implement and independently test a version-compatible Wazuh-to-TheHive connector; none is included in this repository. Check authentication, certificate validation, alert mapping, errors, retries and duplicate handling with synthetic events.
6. Enroll disposable lab endpoints and replay authorized SSH and account-change scenarios. Test both positive and negative cases, particularly different users/hosts and nonprivileged groups. Record sanitized evidence and any failures.
7. Document approval and rollback before any containment action. Verify service health after stopping or reverting it.

Do not claim end-to-end alert delivery until the connector and both services have been tested together. Keep the offline Python preview separate; it does not send alerts.

## Current verification status

Docker Compose is installed in the review environment, but Docker Engine access was denied to the review session. This separate vendor-based plan has not been deployed or integration-tested. The [sanitized original stack](../deploy/full-lab/README.md) is available separately and has its own training-only limitations.
