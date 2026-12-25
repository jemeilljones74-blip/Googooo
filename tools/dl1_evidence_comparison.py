"""DL1.34 conservative evidence compatibility gate."""
from typing import Any
REQUIRED_MATCH_FIELDS=("construct","assay_geometry","atp_uM","temperature_C","load_pN")

def compatibility(record_a:dict[str,Any],record_b:dict[str,Any],observable:str)->dict[str,Any]:
    if observable not in record_a.get("observable",[]) or observable not in record_b.get("observable",[]):
        raise ValueError("observable must be present in both evidence records")
    if record_a.get("mechanism_class") != record_b.get("mechanism_class"):
        return {"comparable":False,"reason":"mechanism classes differ","matched_fields":[],"unknown_or_mismatched_fields":list(REQUIRED_MATCH_FIELDS)}
    matched=[]; unresolved=[]
    ca,cb=record_a.get("conditions",{}),record_b.get("conditions",{})
    for field in REQUIRED_MATCH_FIELDS:
        a,b=ca.get(field),cb.get(field)
        if a is not None and b is not None and a==b: matched.append(field)
        else: unresolved.append(field)
    return {"comparable":not unresolved,"reason":"all required condition fields match" if not unresolved else "condition metadata incomplete or mismatched","matched_fields":matched,"unknown_or_mismatched_fields":unresolved,"observable":observable}

def validate_registry(records:list[dict[str,Any]])->list[str]:
    errors=[]; seen=set()
    for i,r in enumerate(records):
        rid=r.get("id")
        if not rid or rid in seen: errors.append(f"record {i}: missing or duplicate id")
        seen.add(rid)
        for field in ("doi","mechanism_class","observable","conditions"):
            if not r.get(field): errors.append(f"record {rid}: missing {field}")
        if r.get("condition_completeness") not in {"partial","complete"}: errors.append(f"record {rid}: invalid completeness label")
    return errors
