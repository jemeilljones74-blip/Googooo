# MAL GALAXY Infrastructure Bring-up

Status: deployment blueprint; no host has been provisioned by this repository change.

## Target for the first operational environment

Use a single Linux host for the first controlled deployment. Keep the platform portable so additional compute nodes can be added later.

- Linux host: Ubuntu Server LTS or Debian stable, x86_64, 4 vCPU / 8 GB RAM / 100 GB SSD as a practical development starting point (not a production capacity guarantee).
- Docker Engine + Docker Compose plugin.
- PostgreSQL 16 with a persistent volume.
- MAL GALAXY control plane from the repository's existing `MAL-GALAXY/docker-compose.yml`.
- Reverse proxy / TLS termination in front of the API; do not publish the admin API directly to the public internet.
- Separate worker host or isolated execution service before enabling untrusted repository builds.
- Backups stored outside the host and tested by restoring to a separate environment.

For virtualization owned by MAL, Proxmox VE is a possible later host layer. It supports KVM virtual machines, LXC containers, clustering, networking and multiple storage backends. Do not install a bare-metal hypervisor on a computer containing data you need: its installer repartitions selected disks.

## Automated host baseline and bootstrap

- For a new Ubuntu 24.04 VM, provide `cloud-init/ubuntu-24.04.yaml` as the instance's user-data. It installs Docker, Compose, UFW, Fail2ban and unattended security updates; SSH is key-only and inbound traffic is denied except SSH.
- On an existing Ubuntu 24.04 host, review and apply the cloud-init settings manually rather than blindly overwriting SSH or firewall policy.
- After cloning the repository, run `sudo bash MAL-GALAXY/infra/bootstrap-single-node.sh`. It creates a protected `.env` with unique cryptographically random database, admin and worker secrets, then starts the private Compose stack. It refuses to overwrite an existing `.env`.
- The bootstrap prints the admin token once. Save it in a password manager immediately. It does not configure public ingress or DNS.

## Local / staging bring-up

1. Provision a Linux VM with the resources above.
2. Install Docker Engine and the Compose plugin using the operating system's official instructions, or use the cloud-init profile for a fresh Ubuntu 24.04 host.
3. Clone this repository and check out `mal-galaxy/release-1`.
4. Copy `MAL-GALAXY/infra/.env.example` to `MAL-GALAXY/.env`; generate unique random secrets for every required variable. Never commit `.env`.
5. From the repository root, run:

   ```sh
   docker compose --env-file MAL-GALAXY/.env -f MAL-GALAXY/docker-compose.yml config
   docker compose --env-file MAL-GALAXY/.env -f MAL-GALAXY/docker-compose.yml up -d --build
   ```

6. Confirm the health endpoint locally on the host: `curl -fsS http://127.0.0.1:8000/health`.
7. Open the dashboard through an authenticated, TLS-protected reverse proxy only after the proxy and firewall rules have been reviewed.

The compose file binds the API to `127.0.0.1:8000` intentionally. Do not change it to `0.0.0.0` as a shortcut.

## Release gates before real customer applications

- [ ] Confirm the exact commit and CI run for the release.
- [ ] Confirm the API health check and PostgreSQL persistence after restart.
- [ ] Configure a trusted reverse proxy, TLS, DNS, firewall and rate limits.
- [ ] Store secrets in a secret manager or protected host environment; rotate bootstrap credentials.
- [ ] Configure off-host encrypted backups and complete a restore test.
- [ ] Add user identity, organization boundaries, RBAC and audit trails.
- [ ] Deploy the build worker in a separate, disposable, resource-limited sandbox. Never execute customer source code in the control-plane container or with host privileges.
- [ ] Verify build provenance, SBOM, image signature and GALAXY DNA admission before deployment.
- [ ] Add a runtime scheduler, private image registry, app ingress, logs, metrics, quotas and rollback.
- [ ] Run a security review and disaster-recovery exercise.

## What this does not do

This blueprint does not buy or provision a cloud VM, create DNS records, obtain a public IP, configure a customer account, or make a production service live. Those actions require a real infrastructure account, explicit billing authorization, domain ownership and secrets configured by the account owner. The existing control plane queues builds; it does not yet provide a complete isolated builder and public application runtime.

## Why Proxmox later

For a MAL-owned hardware cluster, Proxmox VE can manage VMs and containers on owned servers. Begin with a lab host, then add independent nodes and shared/distributed storage only after backup, network segmentation and recovery have been validated. A single host is not high availability.
