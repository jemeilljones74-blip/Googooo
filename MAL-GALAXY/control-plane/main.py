import os
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, String, Integer, DateTime, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

url=os.getenv("DATABASE_URL","sqlite:///./mal_galaxy.db")
engine=create_engine(url,connect_args={"check_same_thread":False} if url.startswith("sqlite") else {},pool_pre_ping=True)
class Base(DeclarativeBase): pass
class Application(Base):
    __tablename__="applications"
    id:Mapped[int]=mapped_column(Integer,primary_key=True)
    name:Mapped[str]=mapped_column(String(100),unique=True,index=True)
    repository:Mapped[str]=mapped_column(String(500))
    branch:Mapped[str]=mapped_column(String(120),default="main")
    runtime:Mapped[str]=mapped_column(String(30),default="python")
    status:Mapped[str]=mapped_column(String(30),default="registered")
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))
class Deployment(Base):
    __tablename__="deployments"
    id:Mapped[int]=mapped_column(Integer,primary_key=True)
    app_id:Mapped[int]=mapped_column(Integer,index=True)
    status:Mapped[str]=mapped_column(String(30),default="queued")
    commit_ref:Mapped[str]=mapped_column(String(160),default="")
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))
Base.metadata.create_all(engine)
app=FastAPI(title="MAL GALAXY Control Plane",version="0.1.0")
class AppInput(BaseModel):
    name:str=Field(min_length=2,max_length=100,pattern=r"^[a-zA-Z0-9][a-zA-Z0-9-]*$")
    repository:str=Field(min_length=1,max_length=500)
    branch:str="main"
    runtime:str=Field(default="python",pattern=r"^(python|node|static|docker)$")
def out(x): return {"id":x.id,"name":x.name,"repository":x.repository,"branch":x.branch,"runtime":x.runtime,"status":x.status,"created_at":x.created_at.isoformat()}
@app.get("/health")
def health(): return {"status":"ok","service":"MAL GALAXY","mode":"control-plane-only"}
@app.get("/api/apps")
def list_apps():
    with Session(engine) as s: return [out(x) for x in s.scalars(select(Application).order_by(Application.id.desc())).all()]
@app.post("/api/apps",status_code=201)
def create_app(data:AppInput):
    with Session(engine) as s:
        if s.scalar(select(Application).where(Application.name==data.name)): raise HTTPException(409,"Application name already exists")
        x=Application(**data.model_dump());s.add(x);s.commit();s.refresh(x);return out(x)
@app.delete("/api/apps/{app_id}",status_code=204)
def delete_app(app_id:int):
    with Session(engine) as s:
        x=s.get(Application,app_id)
        if not x: raise HTTPException(404,"Application not found")
        s.delete(x);s.commit()
@app.post("/api/apps/{app_id}/deploy",status_code=201)
def request_deploy(app_id:int,commit_ref:str=""):
    with Session(engine) as s:
        x=s.get(Application,app_id)
        if not x: raise HTTPException(404,"Application not found")
        d=Deployment(app_id=app_id,commit_ref=commit_ref[:160],status="queued")
        s.add(d);x.status="deployment-requested";s.commit();s.refresh(d)
        return {"id":d.id,"app_id":d.app_id,"status":d.status,"commit_ref":d.commit_ref,"note":"Queued in control plane only. Build and runtime workers are not yet connected."}
@app.get("/api/deployments")
def list_deployments():
    with Session(engine) as s:
        return [{"id":d.id,"app_id":d.app_id,"status":d.status,"commit_ref":d.commit_ref,"created_at":d.created_at.isoformat()} for d in s.scalars(select(Deployment).order_by(Deployment.id.desc())).all()]
