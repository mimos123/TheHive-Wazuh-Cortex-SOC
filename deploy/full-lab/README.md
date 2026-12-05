# Original TP5 SOC lab — sanitized copy

This directory contains the original instructor-provided lab configuration, included with the owner's confirmed permission, with credentials removed and local setup added. It retains Wazuh Manager, Indexer and Dashboard 4.14.9; TheHive 5.8.1; Cortex 4.1.0; Elasticsearch 8.19.23; Mailpit; certificate generation; both Ubuntu endpoints; Wazuh rules and forwarding integration; and the Cortex firewall responder.

**Training only. Do not deploy this stack on a public or production network.** The original design disables Elasticsearch authentication, uses a privileged Cortex container with Docker-in-Docker, and grants the target `NET_ADMIN`. The Cortex responder disables TLS verification, the Wazuh-to-TheHive connection uses HTTP, the manager's syslog configuration disables hostname verification, and the SSH simulation skips host-key verification. Mailpit accepts unauthenticated training mail. These behaviors are preserved for the original exercise and are not a secure production configuration. A malicious process or user with access to this lab could affect the lab host or intercept data. Use a disposable isolated VM and synthetic data only.

The firewall responder is **not automatic** in the original manager configuration, but it can be invoked by an authorized analyst after configuring Cortex. Do not enable or run it unless the target is disposable and you have checked the scope and rollback procedure. The copied connector may include the original event in TheHive alerts and log API error excerpts; never forward confidential logs or credentials.

## What was sanitized

- Hardcoded TheHive secret, Wazuh/indexer/API passwords and endpoint passwords were replaced by environment variables generated locally. The original indexer user hashes and dashboard password file are not shipped.
- `setup_lab.py` generates unique random credentials and bcrypt hashes in ignored `.env` and `runtime/` files. It refuses to overwrite existing credentials. The TheHive API key starts empty and must be configured after TheHive setup.
- The Compose project is named `tp5-portfolio`, with separate default host ports and a different subnet from the original `tp5` lab. Verify the subnet and ports are unused before starting. Do not run two copies that share volumes or conflict on addresses.
- The original container configuration, connector, rule and responder are retained as a **lab**, with the security limitations above. Host ports are bound to loopback. The private original archive is unchanged.

## Prerequisites

Docker Engine, Docker Compose, Python 3.10+ and network access to download the pinned image tags and Ubuntu packages are required. Image tags and apt packages are not locked by digest. Allocate enough memory and disk for all services and satisfy the version-specific Wazuh/Elasticsearch Linux host requirements, including `vm.max_map_count` where applicable. On Windows use a Linux-container-capable Docker Desktop environment. TheHive may require a license; check its current terms and initialize it as required.

In a terminal opened in this directory, create a virtual environment and install the setup dependency:

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-setup.txt
python setup_lab.py
docker compose --env-file .env config --quiet
docker compose --env-file .env up -d --build
docker compose --env-file .env ps
```

If PowerShell activation is unavailable, invoke `.\.venv\Scripts\python.exe` directly. The generated `.env` contains secrets: protect it using your OS's file permissions; Windows ACLs are inherited from the parent directory. `.env.example` contains public placeholders for syntax checking only; never use it to start the lab. `docker compose config` **without `--quiet` prints interpolated secrets**. Do not share that output, `.env`, `runtime/`, certificates, volumes or raw logs. If setup stops partway through, inspect the local files before cleaning up; the script refuses to overwrite them.

Default loopback URLs are `https://localhost:18443` (Wazuh Dashboard), `http://localhost:19100` (TheHive), `http://localhost:19101` (Cortex), and `http://localhost:18125` (Mailpit). The dashboard uses lab-generated certificates and is not a trusted public service. Configure ports with `WAZUH_PORT`, `THEHIVE_PORT`, `CORTEX_PORT`, and `MAILPIT_PORT` in `.env`. Configure `LAB_SUBNET`, `LAB_WS_IP`, `LAB_SERVER_IP`, and `LAB_MAILPIT_IP` together if the defaults overlap an existing network.

## Complete lab setup

The endpoint image intentionally **does not include Wazuh agents**: install and enroll agents separately using the Wazuh Dashboard instructions for each endpoint, then verify they are active. Initialize TheHive and Cortex and replace any vendor default credentials. Create a dedicated TheHive service account/API key, put it in the ignored `.env` as `THEHIVE_API_KEY`, and recreate the manager with `docker compose --env-file .env up -d --no-deps --force-recreate wazuh.manager`. Configure the TheHive–Cortex connection and analyzer runner following the relevant version's documentation. These are separate manual steps; starting containers alone does not establish integration.

After verifying enrollment and connectivity, run the authorized scenarios on disposable lab hosts. The `ssh-login-test` command generates failed SSH logins, while `new-admin-account` creates a test user and adds it to `sudo`; remove the test account afterward. The supplied rule `100100` correlates by log location, not by matching username, and lacks an explicit sudo-group check. It can correlate unrelated events; validate with `wazuh-logtest` before relying on it.

## Verification status and provenance

The original `tp5` stack was reported running; the owner supplied output showing both agents active, and the original TheHive and Cortex status APIs responded. This sanitized copy's Compose model and secret-generation script were checked locally, but **its images, startup, agent enrollment, API delivery, analyzer execution and responder/rollback have not been tested**. It has different secrets, ports and subnet, so the original stack's status does not validate this copy.

The instructor-provided material is reproduced with the project owner's stated permission. Existing attribution and license notices are retained: the Wazuh integration wrapper carries a GPLv2 notice ([license text](LICENSES/GPL-2.0.txt)), and the responder metadata declares AGPL-V3 ([license text](LICENSES/AGPL-3.0.txt)). Review each component's license and vendor image terms independently before redistribution or use.
