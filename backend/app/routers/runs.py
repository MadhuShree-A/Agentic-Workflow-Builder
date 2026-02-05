from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List

from ..db.database import get_db
from ..db.models import Workflow, Run, StepRun
from ..db.schemas import RunResponse, RunListResponse
from ..services.executor import WorkflowExecutor

router = APIRouter(tags=["runs"])

@router.post("/workflows/{workflow_id}/run", response_model=RunResponse)
async def run_workflow(workflow_id: int, db: Session = Depends(get_db)):
    """
    Execute a workflow synchronously.
    Returns the completed run with all step results.
    """
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    if not workflow.steps:
        raise HTTPException(status_code=400, detail="Workflow has no steps")
    
    executor = WorkflowExecutor(db)
    run = await executor.execute_workflow(workflow_id)
    
    # Refresh to get all relationships
    db.refresh(run)
    
    return run

@router.get("/runs", response_model=List[RunListResponse])
def list_runs(
    workflow_id: int = None, 
    limit: int = 20, 
    db: Session = Depends(get_db)
):
    """List execution runs, optionally filtered by workflow."""
    query = db.query(Run).join(Workflow)
    
    if workflow_id:
        query = query.filter(Run.workflow_id == workflow_id)
    
    runs = query.order_by(Run.started_at.desc()).limit(limit).all()
    
    result = []
    for run in runs:
        passed = sum(1 for sr in run.step_runs if sr.status == "passed")
        failed = sum(1 for sr in run.step_runs if sr.status == "failed")
        
        result.append(RunListResponse(
            id=run.id,
            workflow_id=run.workflow_id,
            workflow_name=run.workflow.name,
            status=run.status,
            started_at=run.started_at,
            finished_at=run.finished_at,
            total_steps=len(run.step_runs),
            passed_steps=passed,
            failed_steps=failed
        ))
    
    return result

@router.get("/runs/{run_id}", response_model=RunResponse)
def get_run(run_id: int, db: Session = Depends(get_db)):
    """Get detailed information about a specific run."""
    run = db.query(Run).filter(Run.id == run_id).first()
    
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    return run

@router.delete("/runs/{run_id}")
def delete_run(run_id: int, db: Session = Depends(get_db)):
    """Delete a specific run and its step runs."""
    run = db.query(Run).filter(Run.id == run_id).first()
    
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    db.delete(run)
    db.commit()
    
    return {"message": "Run deleted successfully"}
