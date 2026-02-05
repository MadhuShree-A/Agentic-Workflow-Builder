from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# Step Schemas
class StepBase(BaseModel):
    order: int
    model: str = "kimi-k2p5"
    prompt: str
    completion_type: str = "contains"
    completion_value: str = ""
    max_retries: int = 3

class StepCreate(StepBase):
    pass

class StepUpdate(BaseModel):
    order: Optional[int] = None
    model: Optional[str] = None
    prompt: Optional[str] = None
    completion_type: Optional[str] = None
    completion_value: Optional[str] = None
    max_retries: Optional[int] = None

class StepResponse(StepBase):
    id: int
    workflow_id: int
    
    class Config:
        from_attributes = True

# Workflow Schemas
class WorkflowBase(BaseModel):
    name: str

class WorkflowCreate(WorkflowBase):
    steps: List[StepCreate] = []

class WorkflowUpdate(BaseModel):
    name: Optional[str] = None
    steps: Optional[List[StepCreate]] = None

class WorkflowResponse(WorkflowBase):
    id: int
    created_at: datetime
    updated_at: datetime
    steps: List[StepResponse] = []
    
    class Config:
        from_attributes = True

class WorkflowListResponse(BaseModel):
    id: int
    name: str
    created_at: datetime
    step_count: int
    
    class Config:
        from_attributes = True

# StepRun Schemas
class StepRunResponse(BaseModel):
    id: int
    step_id: int
    status: str
    retries: int
    llm_response: Optional[str] = None
    logs: str
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Run Schemas
class RunResponse(BaseModel):
    id: int
    workflow_id: int
    status: str
    started_at: datetime
    finished_at: Optional[datetime] = None
    step_runs: List[StepRunResponse] = []
    
    class Config:
        from_attributes = True

class RunListResponse(BaseModel):
    id: int
    workflow_id: int
    workflow_name: str
    status: str
    started_at: datetime
    finished_at: Optional[datetime] = None
    total_steps: int
    passed_steps: int
    failed_steps: int
    
    class Config:
        from_attributes = True
