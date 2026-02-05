from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..db.database import get_db
from ..db.models import Workflow, Step
from ..db.schemas import (
    WorkflowCreate, 
    WorkflowUpdate, 
    WorkflowResponse, 
    WorkflowListResponse
)

router = APIRouter(prefix="/workflows", tags=["workflows"])

@router.post("", response_model=WorkflowResponse)
def create_workflow(workflow: WorkflowCreate, db: Session = Depends(get_db)):
    """Create a new workflow with steps."""
    db_workflow = Workflow(name=workflow.name)
    db.add(db_workflow)
    db.commit()
    db.refresh(db_workflow)
    
    # Add steps
    for i, step_data in enumerate(workflow.steps):
        step = Step(
            workflow_id=db_workflow.id,
            order=step_data.order if step_data.order else i + 1,
            model=step_data.model,
            prompt=step_data.prompt,
            completion_type=step_data.completion_type,
            completion_value=step_data.completion_value,
            max_retries=step_data.max_retries
        )
        db.add(step)
    
    db.commit()
    db.refresh(db_workflow)
    
    return db_workflow

@router.get("", response_model=List[WorkflowListResponse])
def list_workflows(db: Session = Depends(get_db)):
    """List all workflows."""
    workflows = db.query(Workflow).order_by(Workflow.created_at.desc()).all()
    
    return [
        WorkflowListResponse(
            id=w.id,
            name=w.name,
            created_at=w.created_at,
            step_count=len(w.steps)
        )
        for w in workflows
    ]

@router.get("/{workflow_id}", response_model=WorkflowResponse)
def get_workflow(workflow_id: int, db: Session = Depends(get_db)):
    """Get a specific workflow with all its steps."""
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    return workflow

@router.put("/{workflow_id}", response_model=WorkflowResponse)
def update_workflow(
    workflow_id: int, 
    workflow_update: WorkflowUpdate, 
    db: Session = Depends(get_db)
):
    """Update a workflow and its steps."""
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    # Update name if provided
    if workflow_update.name:
        workflow.name = workflow_update.name
    
    # Update steps if provided
    if workflow_update.steps is not None:
        # Delete existing steps
        db.query(Step).filter(Step.workflow_id == workflow_id).delete()
        
        # Add new steps
        for i, step_data in enumerate(workflow_update.steps):
            step = Step(
                workflow_id=workflow_id,
                order=step_data.order if step_data.order else i + 1,
                model=step_data.model,
                prompt=step_data.prompt,
                completion_type=step_data.completion_type,
                completion_value=step_data.completion_value,
                max_retries=step_data.max_retries
            )
            db.add(step)
    
    db.commit()
    db.refresh(workflow)
    
    return workflow

@router.delete("/{workflow_id}")
def delete_workflow(workflow_id: int, db: Session = Depends(get_db)):
    """Delete a workflow and all its steps and runs."""
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    db.delete(workflow)
    db.commit()
    
    return {"message": "Workflow deleted successfully"}
