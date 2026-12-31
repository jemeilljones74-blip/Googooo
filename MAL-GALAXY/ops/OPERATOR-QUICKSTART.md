# MAL GALAXY operator quickstart

This guide brings up the current private control-plane foundation. It does not deploy the unfinished public multi-tenant hosting product. Keep the service private.

## A. Local/private development

Prerequisites: Linux, Docker Engine with Compose v2, Git, and Python 3.12 for optional tests.

```bash
git clone https://github.com/jemeilljones74-blip/Googooo.git
cd Googooo
git switch mal-galaxy/release-1
cd MAL-GALAXY
cp .env.example .env
```

Edit `.env` locally. Generate fresh random values for `POSTGRES_PASSWORD`, `MAL_GALAXY_ADMIN_TOKEN`, and `MAL_GALAXY_WORKER_TOKEN`. Set `DATABASE_URL` to use the same database password and the Compose service hostname `db`. Do not commit `.env`.

Run the local preflight before starting containers:

```bash
chmod 600 .env
bash ops/preflight.sh
```

The preflight checks Docker/Compose availability, required secret lengths and separation, PostgreSQL URL configuration, the separate signer environment file, file permissions, and Compose syntax. It never prints secret values and does not provision cloud infrastructure.

Generate a dedicated GALAXY DNA key pair using the repository script. Keep the private key in a protected secret store; the control plane receives only the public verification key. Follow the signer setup instructions in the repository and create the local signer environment file with restrictive permissions.

Start the private foundation:

```bash
docker compose config --quiet
docker compose up --build -d
docker compose ps
curl --fail http://127.0.0.1:8000/health
```

Check database readiness through the API's readiness endpoint from the host if configured, then inspect logs:

```bash
docker compose logs --tail=100 api db dna-signer
```

Stop without deleting persistent database data:

```bash
docker compose down
```

Do not use `docker compose down -v` unless you intentionally want to delete local database and registry volumes.

## B. Private registry

The registry profile is loopback-only. From the MAL-GALAXY directory, run:

```bash
bash registry/bootstrap-registry.sh
```

Use a unique long password when prompted. This starts the registry on 127.0.0.1:5000 only. It is not a remote production registry endpoint and must not be exposed directly to the internet. Remote builders need a TLS-protected private network endpoint, scoped credentials, and verified certificate trust.

## C. Render private control-plane provisioning

1. Open https://dashboard.render.com/ and sign in to the authorized hosting account.
2. Choose New → Blueprint.
3. Connect repository `jemeilljones74-blip/Googooo`.
4. Select branch `mal-galaxy/release-1` and the root `render.yaml`.
5. Review the private service and PostgreSQL resources, region, plan limits and recurring costs.
6. Supply only the GALAXY DNA public verification key when prompted. Never provide the private signing key.
7. Have the account owner review and approve provisioning in Render.
8. Wait for deployment; verify service health and PostgreSQL connectivity using Render's private networking and logs.

Do not create a public web service from the current control plane. The Render blueprint is for a private foundation only.

## D. What is not yet operational

The following still require implementation and evidence before public launch:
- user login, MFA, organization roles and tenant isolation;
- disposable rootless build executor with resource and network isolation;
- authenticated private registry integration for the executor;
- independent SBOM scanning and DNA signing/admission flow;
- runtime scheduler and isolated application workloads;
- public gateway, domain ownership verification and TLS;
- backups, restore exercise, monitoring and external security review.

A green CI workflow validates the tested CI stack. It does not provision Render resources or establish that the public product is live.

## E. Safe launch rule

Keep the control plane private. Do not publish database, registry, worker, signer or admin ports. Do not run untrusted repository code on the control-plane host. Only open public application routing after tenant isolation and runtime isolation tests pass and the infrastructure account owner approves the production change.
