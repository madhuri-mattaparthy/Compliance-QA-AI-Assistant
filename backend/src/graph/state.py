import operator
from typing import Any, Dict, List, Optional, Tuple,Annotated, TypedDict


class ComplianceIssue(TypedDict):
    description: str
    timestamp:Optional[str]
    severity:str
    category:str
    
class VideoAuditState(TypedDict):
    ''' 
    Defines the data schema for langgraph execution content.
    '''
    video_id:str
    video_url:str
    
    transcript:Optional[str]
    ocr_text:List[str]
    local_file_path:Optional[str]
    video_metadata:Dict[str, Any]
    
    compliance_results:Annotated[List[ComplianceIssue],operator.add]
    
    final_status :str
    final_report:str
    
    errors: Annotated[List[str],operator.add]
    