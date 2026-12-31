import hmac
import hashlib
import json
import os
import re
import secrets
from contextvars import ContextVar
from datetime import datetime, timezone, timedelta
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field, HttpUrl
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, create_engine, inspect, select, text as sql_text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from galaxy_dna import canonical_json, sha256_hex, verify_manifest

def normalize_database_url(value: str) -> str:
    """Use the installed psycopg 3 driver for Render/Postgres connection URLs."""
    if value.startswith("postgres://"):
        return "postgresql+psycopg://" + value.removeprefix("postgres://")
    if value.startswith("postgresql://"):
        return "postgresql+psycopg://" + value.removeprefix("postgresql://")
    return value


DATABASE_URL = normalize_database_url(os.getenv("DATABASE_URL", "sqlite:///./mal_galaxy.db"))
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
    pool_pre_ping=True,
)


def now():
    return datetime.now(timezone.utc)


_request_id: ContextVar[str] = ContextVar("mal_galaxy_request_id", default="")


class Base(DeclarativeBase):
    pass


class Application(Base):
    __tablename__ = "applications"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    repository: Mapped[str] = mapped_column(String(500))
    branch: Mapped[str] = mapped_column(String(120), default="main")
    runtime: Mapped[str] = mapped_column(String(30), default="python")
    status: Mapped[str] = mapped_column(String(30), default="registered")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class Deployment(Base):
    __tablename__ = "deployments"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    app_id: Mapped[int] = mapped_column(ForeignKey("applications.id", ondelete="CASCADE"), index=True)
    status: Mapped[str] = mapped_column(String(30), default="queued", index=True)
    commit_ref: Mapped[str] = mapped_column(String(160), default="")
    image_digest: Mapped[str] = mapped_column(String(200), default="")
    error: Mapped[str] = mapped_column(Text, default="")
    lease_token_hash: Mapped[str] = mapped_column(String(64), default="")
    lease_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    heartbeat_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    attempt_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class ReleaseAttestation(Base):
    __tablename__ = "release_attestations"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    deployment_id: Mapped[int] = mapped_column(ForeignKey("deployments.id", ondelete="CASCADE"), unique=True, index=True)
    manifest_json: Mapped[str] = mapped_column(Text)
    manifest_sha256: Mapped[str] = mapped_column(String(64))
    key_id: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class SecurityAuditEvent(Base):
    __tablename__ = "security_audit_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    actor: Mapped[str] = mapped_column(String(80), nullable=False)
    action: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    resource_type: Mapped[str] = mapped_column(String(60), nullable=False)
    resource_id: Mapped[str] = mapped_column(String(120), default="")
    details_json: Mapped[str] = mapped_column(Text, default="{}")
    event_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)


class DeploymentEvent(Base):
    __tablename__ = "deployment_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    deployment_id: Mapped[int] = mapped_column(ForeignKey("deployments.id", ondelete="CASCADE"), index=True)
    event_type: Mapped[str] = mapped_column(String(40))
    message: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


Base.metadata.create_all(engine)


def migrate_deployment_leases():
    """Idempotently add worker lease columns to databases created by earlier releases."""
    with engine.begin() as connection:
        existing = {column["name"] for column in inspect(connection).get_columns("deployments")}
        dialect = connection.dialect.name
        timestamp_type = "TIMESTAMP WITH TIME ZONE" if dialect == "postgresql" else "DATETIME"
        additions = {
            "lease_token_hash": "VARCHAR(64) NOT NULL DEFAULT ''",
            "lease_expires_at": f"{timestamp_type} NULL",
            "heartbeat_at": f"{timestamp_type} NULL",
            "attempt_count": "INTEGER NOT NULL DEFAULT 0",
        }
        for column_name, definition in additions.items():
            if column_name not in existing:
                connection.execute(sql_text(
                    f"ALTER TABLE deployments ADD COLUMN {column_name} {definition}"
                ))


migrate_deployment_leases()
_production_mode = os.getenv("MAL_GALAXY_ENV", "development").lower() == "production"
app = FastAPI(
    title="MAL GALAXY Control Plane",
    version="0.5.0",
    docs_url=None if _production_mode else "/docs",
    redoc_url=None if _production_mode else "/redoc",
    openapi_url=None if _production_mode else "/openapi.json",
)


@app.middleware("http")
async def galaxy_security_headers(request, call_next):
    """Apply conservative browser protections to dashboard and API responses."""
    request_id = secrets.token_hex(16)
    token = _request_id.set(request_id)
    try:
        response = await call_next(request)
    finally:
        _request_id.reset(token)
    response.headers["X-Request-ID"] = request_id
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    response.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; base-uri 'self'; object-src 'none'; "
        "frame-ancestors 'none'; form-action 'self'; "
        "script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'",
    )
    if request.url.path.startswith(("/api/", "/internal/")):
        response.headers["Cache-Control"] = "no-store"
        response.headers["Pragma"] = "no-cache"
    if _production_mode and request.url.scheme == "https":
        response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    return response


class AppInput(BaseModel):
    name: str = Field(min_length=2, max_length=100, pattern=r"^[a-zA-Z0-9][a-zA-Z0-9-]*$")
    repository: str = Field(min_length=1, max_length=500)
    branch: str = Field(default="main", min_length=1, max_length=120)
    runtime: Literal["python", "node", "static", "docker"] = "python"


class DNAVerifyInput(BaseModel):
    manifest: dict


class WorkerResult(BaseModel):
    status: Literal["image_ready", "failed"]
    image_digest: str = Field(default="", max_length=200)
    manifest: dict | None = None
    error: str = Field(default="", max_length=4000)


class WorkerHeartbeat(BaseModel):
    progress: str = Field(default="", max_length=500)


def app_out(x):
    return {
        "id": x.id, "name": x.name, "repository": x.repository, "branch": x.branch,
        "runtime": x.runtime, "status": x.status, "created_at": x.created_at.isoformat(),
    }


def deployment_out(d):
    return {
        "id": d.id, "app_id": d.app_id, "status": d.status, "commit_ref": d.commit_ref,
        "image_digest": d.image_digest, "error": d.error,
        "attempt_count": d.attempt_count,
        "lease_expires_at": d.lease_expires_at.isoformat() if d.lease_expires_at else None,
        "created_at": d.created_at.isoformat(), "updated_at": d.updated_at.isoformat(),
    }


def add_event(session, deployment_id, event_type, message):
    session.add(DeploymentEvent(
        deployment_id=deployment_id, event_type=event_type, message=message[:4000]
    ))


def add_security_audit(session, action: str, resource_type: str, resource_id: str = "", details: dict | None = None):
    # Deterministic digest supports later integrity checks; export/anchor the ledger
    # externally because a database administrator could otherwise rewrite rows and hashes.
    created = now()
    audit_details = {**(details or {}), "request_id": _request_id.get()}
    payload = {
        "actor": "admin-service-token",
        "action": action,
        "resource_type": resource_type,
        "resource_id": str(resource_id),
        "details": audit_details,
        "created_at": created.isoformat(),
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    session.add(SecurityAuditEvent(
        actor=payload["actor"], action=action, resource_type=resource_type,
        resource_id=str(resource_id), details_json=json.dumps(audit_details, sort_keys=True),
        event_sha256=hashlib.sha256(encoded).hexdigest(), created_at=created,
    ))


def _configured_service_secret(name: str):
    value = os.getenv(name, "")
    if not value:
        raise HTTPException(503, f"Service authentication is disabled: {name} is not configured")
    # Production requires independently generated high-entropy credentials.
    if _production_mode and len(value) < 32:
        raise HTTPException(503, f"Production configuration rejected: {name} must contain at least 32 characters")
    return value


def require_admin(x_admin_token: str = Header(default="")):
    expected = _configured_service_secret("MAL_GALAXY_ADMIN_TOKEN")
    if _production_mode:
        worker_secret = _configured_service_secret("MAL_GALAXY_WORKER_TOKEN")
        if hmac.compare_digest(expected, worker_secret):
            raise HTTPException(503, "Production configuration rejected: admin and worker credentials must be different")
    if not hmac.compare_digest(x_admin_token, expected):
        raise HTTPException(401, "Invalid admin token")


def require_worker(x_worker_token: str = Header(default="")):
    expected = _configured_service_secret("MAL_GALAXY_WORKER_TOKEN")
    if _production_mode:
        admin_secret = _configured_service_secret("MAL_GALAXY_ADMIN_TOKEN")
        if hmac.compare_digest(expected, admin_secret):
            raise HTTPException(503, "Production configuration rejected: admin and worker credentials must be different")
    if not hmac.compare_digest(x_worker_token, expected):
        raise HTTPException(401, "Invalid worker token")


@app.get("/health")
def health():
    """Liveness probe: confirms the web process can answer requests."""
    return {"status": "ok", "service": "MAL GALAXY", "mode": "control-plane-with-worker-queue"}


@app.get("/ready")
def readiness():
    """Readiness probe: confirms the configured database can serve control-plane traffic."""
    try:
        with engine.connect() as connection:
            connection.execute(sql_text("SELECT 1"))
    except SQLAlchemyError as exc:
        raise HTTPException(503, "MAL GALAXY database is not ready") from exc
    return {
        "status": "ready",
        "service": "MAL GALAXY",
        "database": "reachable",
        "mode": "production" if _production_mode else "development",
    }


@app.post("/api/dna/verify", dependencies=[Depends(require_admin)])
def verify_release_dna(data: DNAVerifyInput):
    trusted_key = os.getenv("MAL_GALAXY_DNA_PUBLIC_KEY", "")
    if not trusted_key:
        raise HTTPException(503, "DNA verification is disabled: MAL_GALAXY_DNA_PUBLIC_KEY is not configured")
    try:
        verify_manifest(data.manifest, trusted_key)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return {
        "verified": True,
        "schema": data.manifest.get("schema"),
        "key_id": data.manifest.get("signature", {}).get("key_id"),
        "source": data.manifest.get("source"),
        "artifacts": data.manifest.get("artifacts"),
    }


@app.get("/api/platform", dependencies=[Depends(require_admin)])
def platform_info():
    return {
        "name": "MAL GALAXY",
        "release": "0.5.0",
        "infrastructure": "hybrid",
        "control_plane": "available",
        "admin_authentication": "required",
        "release_dna": "signature-verification-endpoint; trusted public key required",
        "build_worker": "external authenticated worker required; 120-second renewable leases",
        "worker_lease_seconds": 120,
        "worker_lease_recovery": "expired claims can be reclaimed; result and heartbeat require claim token",
        "runtime_orchestrator": "not configured",
        "production_ready": False,
    }


@app.get("/api/apps", dependencies=[Depends(require_admin)])
def list_apps():
    with Session(engine) as s:
        return [app_out(x) for x in s.scalars(select(Application).order_by(Application.id.desc())).all()]


@app.post("/api/apps", status_code=201, dependencies=[Depends(require_admin)])
def create_app(data: AppInput):
    if not data.repository.startswith(("https://github.com/", "https://gitlab.com/")):
        raise HTTPException(422, "Repository must be an HTTPS GitHub or GitLab URL")
    with Session(engine) as s:
        if s.scalar(select(Application).where(Application.name == data.name)):
            raise HTTPException(409, "Application name already exists")
        x = Application(**data.model_dump())
        s.add(x)
        s.flush()
        add_security_audit(s, "application.created", "application", x.id, {"name": x.name, "runtime": x.runtime})
        s.commit()
        s.refresh(x)
        return app_out(x)


@app.delete("/api/apps/{app_id}", status_code=204, dependencies=[Depends(require_admin)])
def delete_app(app_id: int):
    with Session(engine) as s:
        x = s.get(Application, app_id)
        if not x:
            raise HTTPException(404, "Application not found")
        add_security_audit(s, "application.deleted", "application", x.id, {"name": x.name})
        s.delete(x)
        s.commit()


@app.post("/api/apps/{app_id}/deploy", status_code=201, dependencies=[Depends(require_admin)])
def request_deploy(app_id: int, commit_ref: str = ""):
    with Session(engine) as s:
        x = s.get(Application, app_id)
        if not x:
            raise HTTPException(404, "Application not found")
        d = Deployment(app_id=app_id, commit_ref=commit_ref[:160], status="queued")
        s.add(d)
        s.flush()
        add_event(s, d.id, "queued", "Deployment accepted into the MAL GALAXY build queue.")
        add_security_audit(s, "deployment.queued", "deployment", d.id, {"application_id": x.id, "commit_ref_supplied": bool(commit_ref)})
        x.status = "deployment-queued"
        s.commit()
        s.refresh(d)
        return deployment_out(d)


@app.get("/api/deployments", dependencies=[Depends(require_admin)])
def list_deployments():
    with Session(engine) as s:
        return [deployment_out(d) for d in s.scalars(select(Deployment).order_by(Deployment.id.desc())).all()]


@app.get("/api/deployments/{deployment_id}/events", dependencies=[Depends(require_admin)])
def deployment_events(deployment_id: int):
    with Session(engine) as s:
        if not s.get(Deployment, deployment_id):
            raise HTTPException(404, "Deployment not found")
        events = s.scalars(
            select(DeploymentEvent).where(DeploymentEvent.deployment_id == deployment_id)
            .order_by(DeploymentEvent.id.asc())
        ).all()
        return [{"id": e.id, "type": e.event_type, "message": e.message, "created_at": e.created_at.isoformat()} for e in events]


def _lease_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _require_deployment_lease(deployment: Deployment, token: str):
    if not token or not deployment.lease_token_hash:
        raise HTTPException(401, "A valid worker lease token is required")
    if not hmac.compare_digest(deployment.lease_token_hash, _lease_hash(token)):
        raise HTTPException(401, "Worker lease token does not match this deployment")
    expires_at = deployment.lease_expires_at
    if expires_at and expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if not expires_at or expires_at <= now():
        raise HTTPException(409, "Worker lease has expired; reclaim the deployment")
    if deployment.status != "building":
        raise HTTPException(409, f"Deployment is not building (state: {deployment.status})")


@app.post("/internal/worker/claim", dependencies=[Depends(require_worker)])
def claim_build():
    with Session(engine) as s:
        current = now()
        # PostgreSQL uses SKIP LOCKED to coordinate concurrent workers. SQLite is
        # suitable for local tests only and does not provide production queue semantics.
        query = select(Deployment).where(
            (Deployment.status == "queued") |
            ((Deployment.status == "building") & ((Deployment.lease_expires_at.is_(None)) | (Deployment.lease_expires_at < current)))
        ).order_by(Deployment.id.asc()).with_for_update(skip_locked=True)
        d = s.scalar(query)
        if not d:
            return {"job": None}
        app_record = s.get(Application, d.app_id)
        if not app_record:
            d.status = "build_failed"
            d.error = "Registered application was not found."
            d.lease_token_hash = ""
            d.lease_expires_at = None
            add_event(s, d.id, "build_failed", d.error)
            s.commit()
            return {"job": None}
        reclaimed = d.status == "building"
        lease_token = secrets.token_urlsafe(32)
        d.status = "building"
        d.lease_token_hash = _lease_hash(lease_token)
        d.lease_expires_at = current + timedelta(seconds=120)
        d.heartbeat_at = current
        d.attempt_count += 1
        d.updated_at = current
        add_event(
            s, d.id, "lease_reclaimed" if reclaimed else "building",
            "Expired worker lease reclaimed." if reclaimed else "Authenticated worker claimed build job with a 120-second lease."
        )
        s.commit()
        s.refresh(d)
        return {
            "job": {
                **deployment_out(d),
                "lease_token": lease_token,
                "lease_duration_seconds": 120,
                "application": {
                    "id": app_record.id,
                    "name": app_record.name,
                    "repository": app_record.repository,
                    "branch": app_record.branch,
                    "runtime": app_record.runtime,
                },
                "instructions": {
                    "checkout_commit": d.commit_ref or None,
                    "require_immutable_image_digest": True,
                    "require_signed_galaxy_dna_manifest": True,
                    "execute_untrusted_source_only_in_isolated_ephemeral_builder": True,
                    "heartbeat_interval_seconds": 30,
                },
            }
        }


@app.post("/internal/worker/deployments/{deployment_id}/heartbeat", dependencies=[Depends(require_worker)])
def worker_heartbeat(
    deployment_id: int,
    data: WorkerHeartbeat,
    x_worker_lease_token: str = Header(default="")
):
    with Session(engine) as s:
        d = s.get(Deployment, deployment_id)
        if not d:
            raise HTTPException(404, "Deployment not found")
        _require_deployment_lease(d, x_worker_lease_token)
        current = now()
        d.heartbeat_at = current
        d.lease_expires_at = current + timedelta(seconds=120)
        d.updated_at = current
        add_event(s, d.id, "heartbeat", data.progress or "Worker lease renewed.")
        s.commit()
        return {"id": d.id, "status": d.status, "lease_expires_at": d.lease_expires_at.isoformat()}


@app.post("/internal/worker/deployments/{deployment_id}/result", dependencies=[Depends(require_worker)])
def report_build_result(
    deployment_id: int,
    result: WorkerResult,
    x_worker_lease_token: str = Header(default="")
):
    with Session(engine) as s:
        d = s.get(Deployment, deployment_id)
        if not d:
            raise HTTPException(404, "Deployment not found")
        _require_deployment_lease(d, x_worker_lease_token)
        if result.status == "image_ready":
            if not re.fullmatch(r"sha256:[a-f0-9]{64}", result.image_digest):
                raise HTTPException(422, "image_digest must be a sha256 OCI digest")
            if not result.manifest:
                raise HTTPException(422, "A signed MAL GALAXY DNA release manifest is required")
            trusted_key = os.getenv("MAL_GALAXY_DNA_PUBLIC_KEY", "")
            if not trusted_key:
                raise HTTPException(503, "Release admission is disabled: MAL_GALAXY_DNA_PUBLIC_KEY is not configured")
            try:
                verify_manifest(result.manifest, trusted_key)
            except ValueError as exc:
                raise HTTPException(422, f"Release DNA verification failed: {exc}") from exc
            app_record = s.get(Application, d.app_id)
            if not app_record:
                raise HTTPException(409, "Deployment application no longer exists")
            source = result.manifest.get("source", {})
            application = result.manifest.get("application", {})
            build = result.manifest.get("build", {})
            artifacts = result.manifest.get("artifacts", [])
            if application.get("id") != str(app_record.id) or application.get("name") != app_record.name:
                raise HTTPException(422, "Release DNA application identity does not match this deployment")
            if source.get("repository") != app_record.repository:
                raise HTTPException(422, "Release DNA source repository does not match the registered application")
            if d.commit_ref and source.get("commit") != d.commit_ref:
                raise HTTPException(422, "Release DNA source commit does not match the requested deployment commit")
            if build.get("runtime") != app_record.runtime:
                raise HTTPException(422, "Release DNA runtime does not match the registered application")
            image_hex = result.image_digest.removeprefix("sha256:")
            if not any(isinstance(item, dict) and item.get("name") == "image" and item.get("sha256") == image_hex for item in artifacts):
                raise HTTPException(422, "Release DNA must attest the exact reported image digest as artifact 'image'")
            manifest_json = canonical_json(result.manifest).decode("utf-8")
            manifest_hash = sha256_hex(manifest_json.encode("utf-8"))
            attestation = ReleaseAttestation(
                deployment_id=d.id,
                manifest_json=manifest_json,
                manifest_sha256=manifest_hash,
                key_id=result.manifest["signature"]["key_id"],
            )
            s.add(attestation)
            d.status = "image_ready"
            d.image_digest = result.image_digest
            add_event(s, d.id, "dna_verified", f"Signed release DNA verified; manifest_sha256={manifest_hash}; key_id={attestation.key_id}.")
            add_event(s, d.id, "image_ready", "Verified immutable image accepted. Runtime rollout is still pending.")
        else:
            d.status = "build_failed"
            d.error = result.error
            add_event(s, d.id, "build_failed", result.error or "Build worker reported failure.")
        d.lease_token_hash = ""
        d.lease_expires_at = None
        d.heartbeat_at = None
        d.updated_at = now()
        s.commit()
        s.refresh(d)
        return deployment_out(d)


@app.get("/internal/worker/deployments/{deployment_id}", dependencies=[Depends(require_worker)])
def worker_deployment_status(deployment_id: int):
    with Session(engine) as s:
        d = s.get(Deployment, deployment_id)
        if not d:
            raise HTTPException(404, "Deployment not found")
        return {"id": d.id, "status": d.status, "cancelled": d.status == "cancelled"}


@app.post("/api/deployments/{deployment_id}/cancel", dependencies=[Depends(require_admin)])
def cancel_deployment(deployment_id: int):
    with Session(engine) as s:
        d = s.get(Deployment, deployment_id)
        if not d:
            raise HTTPException(404, "Deployment not found")
        if d.status not in ("queued", "building"):
            raise HTTPException(409, f"Cannot cancel deployment in state {d.status}")
        previous_status = d.status
        d.status = "cancelled"
        d.updated_at = now()
        add_security_audit(s, "deployment.cancelled", "deployment", d.id, {"previous_status": previous_status})
        add_event(s, d.id, "cancelled", "Deployment cancelled in the control plane. A worker already running must honor cancellation polling.")
        s.commit()
        s.refresh(d)
        return deployment_out(d)


@app.get("/", response_class=HTMLResponse)
def dashboard():
    return """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>MAL GALAXY</title><style>
:root{color-scheme:dark}body{font:15px system-ui;background:#091321;color:#edf3f8;margin:0}header{padding:24px;background:#12253b;border-bottom:1px solid #34485d}main{max-width:1100px;margin:28px auto;padding:0 16px}.panel{background:#15283d;border:1px solid #30465e;border-radius:12px;padding:18px;margin:14px 0}input,select,button{padding:10px;margin:4px;border-radius:7px;border:1px solid #536b82;background:#0d1b2a;color:white}button{cursor:pointer;background:#c5a15b;color:#17283b;font-weight:bold}table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:10px;border-bottom:1px solid #34485d}.muted{color:#a7b8c9}.warn{color:#f2d28c}pre{white-space:pre-wrap;overflow-wrap:anywhere}
</style></head><body><header><b>MAL GALAXY</b><br><span class="muted">APPLICATION & CLOUD INFRASTRUCTURE PLATFORM · HYBRID</span></header><main>
<section class="panel"><h2>Application control center</h2><p class="warn">Control-plane release 0.5.0. Admin API authentication is required. Build jobs enter an authenticated worker queue. Image creation and live runtime rollout require separately provisioned worker and runtime infrastructure.</p>
<form id="f"><input name="name" placeholder="Application name" required><input name="repository" placeholder="HTTPS GitHub/GitLab URL" required><input name="branch" value="main"><select name="runtime"><option>python</option><option>node</option><option>static</option><option>docker</option></select><button>Register application</button></form><p id="msg" class="muted"></p><p><input id="adminToken" type="password" placeholder="MAL GALAXY admin token"><button onclick="saveToken()">Save session token</button></p></section>
<section class="panel"><h3>Applications</h3><table><thead><tr><th>Name</th><th>Runtime</th><th>State</th><th>Action</th></tr></thead><tbody id="rows"></tbody></table></section>
<section class="panel"><h3>Deployment queue and history</h3><pre id="deploys">Loading…</pre></section>
<section class="panel"><h3>Platform readiness</h3><pre id="platform">Loading…</pre></section></main><script>
function saveToken(){sessionStorage.setItem("malGalaxyAdminToken",document.getElementById("adminToken").value);load().catch(e=>document.getElementById("msg").textContent=e.message)}
async function req(u,o){let r=await fetch(u,{headers:{"Content-Type":"application/json","X-Admin-Token":sessionStorage.getItem("malGalaxyAdminToken")||""},...o});if(!r.ok)throw Error((await r.json()).detail||r.statusText);return r.status===204?null:r.json()}
async function load(){let [a,d,p]=await Promise.all([req("/api/apps"),req("/api/deployments"),req("/api/platform")]);document.getElementById("rows").innerHTML=a.map(x=>"<tr><td>"+x.name+"</td><td>"+x.runtime+"</td><td>"+x.status+"</td><td><button onclick='deploy("+x.id+")'>Queue build</button></td></tr>").join("")||"<tr><td colspan=4>No applications registered.</td></tr>";document.getElementById("deploys").textContent=JSON.stringify(d,null,2);document.getElementById("platform").textContent=JSON.stringify(p,null,2)}
document.getElementById("f").onsubmit=async e=>{e.preventDefault();try{await req("/api/apps",{method:"POST",body:JSON.stringify(Object.fromEntries(new FormData(e.target)))});document.getElementById("msg").textContent="Application registered.";e.target.reset();await load()}catch(x){document.getElementById("msg").textContent=x.message}};
async function deploy(id){try{await req("/api/apps/"+id+"/deploy",{method:"POST"});await load()}catch(x){alert(x.message)}}load();
</script></body></html>"""
