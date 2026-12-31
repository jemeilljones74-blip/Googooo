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

from fastapi.responses import HTMLResponse

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return """<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>MAL GALAXY</title><style>
body{font:15px system-ui;background:#0b1421;color:#edf3f8;margin:0}header{padding:24px;background:#12253b;border-bottom:1px solid #34485d}main{max-width:1100px;margin:28px auto;padding:0 16px}.panel{background:#15283d;border:1px solid #30465e;border-radius:12px;padding:18px;margin:14px 0}input,select,button{padding:10px;margin:4px;border-radius:7px;border:1px solid #536b82;background:#0d1b2a;color:white}button{cursor:pointer;background:#c5a15b;color:#17283b;font-weight:bold}table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:10px;border-bottom:1px solid #34485d}small{color:#a7b8c9}.warn{color:#f2d28c}</style></head><body><header><b>MAL GALAXY</b><br><small>APPLICATION & CLOUD INFRASTRUCTURE PLATFORM</small></header><main><section class='panel'><h2>Application control center</h2><p class='warn'>Release 1 control-plane preview. Deployment requests are queued as records; isolated build workers and live container execution are not connected yet.</p><form id='f'><input name='name' placeholder='Application name' required><input name='repository' placeholder='GitHub repository URL' required><input name='branch' value='main'><select name='runtime'><option>python</option><option>node</option><option>static</option><option>docker</option></select><button>Register application</button></form></section><section class='panel'><h3>Applications</h3><table><thead><tr><th>Name</th><th>Runtime</th><th>State</th><th>Action</th></tr></thead><tbody id='rows'></tbody></table></section><section class='panel'><h3>Recent deployment requests</h3><pre id='deploys'>Loading…</pre></section></main><script>
async function req(u,o){let r=await fetch(u,{headers:{'Content-Type':'application/json'},...o});if(!r.ok)throw Error(await r.text());return r.status===204?null:r.json()}
async function load(){let a=await req('/api/apps'),d=await req('/api/deployments');document.getElementById('rows').innerHTML=a.map(x=>'<tr><td>'+x.name+'</td><td>'+x.runtime+'</td><td>'+x.status+'</td><td><button onclick="deploy('+x.id+')">Queue deploy</button></td></tr>').join('')||'<tr><td colspan=4>No applications registered.</td></tr>';document.getElementById('deploys').textContent=JSON.stringify(d,null,2)}
document.getElementById('f').onsubmit=async e=>{e.preventDefault();try{await req('/api/apps',{method:'POST',body:JSON.stringify(Object.fromEntries(new FormData(e.target)))});e.target.reset();load()}catch(x){alert(x.message)}};
async function deploy(id){try{await req('/api/apps/'+id+'/deploy',{method:'POST'});load()}catch(x){alert(x.message)}}load();
</script></body></html>"""
