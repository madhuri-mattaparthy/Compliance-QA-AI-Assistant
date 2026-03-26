import os
import uuid
import logging

from fastapi import FastAPI,HTTPException
from pydantic import BaseModel
from typing import List, Optional

from dotenv import load_dotenv
load_dotenv(override=True)


from backend.src.api.telemetry import setup_telemetry
setup_telemetry()

from backend.src.graph.workflow import app as compliance_app

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')


app = FastAPI(title="Video Compliance API", version="1.0")

class AuditRequest(BaseModel):
    video_url: str
  
class ComplianceIsuue(BaseModel):
    category: str
    description: str
    severity:str
    
    
class AuditResponse(BaseModel):
    video_id: str
    session_id:str
    status:str
    final_report:str
    compliance_results: List[ComplianceIsuue]
    
    
@app.post("/audit", response_model=AuditResponse)
async def audit_video(request: AuditRequest):
    session_id = str(uuid.uuid4())
    video_id = f"vid_{session_id[:8]}"
    
    initial_inputs = {
        "video_url": request.video_url,
        "video_id": video_id,
        "compliance_results": [],
        "errors": []
    }
    
    try:
        final_state = compliance_app.invoke(initial_inputs)
        
        response = AuditResponse(
            video_id=video_id,
            session_id=session_id,
            status=final_state.get("status","UNKNOWN"),
            final_report=final_state.get("final_report","No report generated"),
            compliance_results=final_state.get("compliance_results",[])
        )
        return response
    except Exception as e:
        logging.error(f"Error processing audit: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

@app.get("/health")
async def health_check():
    return {"status": "ok"}

