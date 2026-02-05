import json
import asyncio
from datetime import datetime
from typing import Optional, Callable
from sqlalchemy.orm import Session

from ..db.models import Workflow, Step, Run, StepRun
from ..core.unbound_client import unbound_client
from .criteria import criteria_evaluator
from .context import context_manager
from ..utils.logger import logger

class WorkflowExecutor:
    """Executes workflows step by step with retry logic."""
    
    def __init__(self, db: Session):
        self.db = db
        self.current_run: Optional[Run] = None
        self.step_outputs: dict = {}
    
    async def execute_workflow(self, workflow_id: int) -> Run:
        """
        Execute a complete workflow.
        
        Args:
            workflow_id: ID of the workflow to execute
        
        Returns:
            The Run object with execution results
        """
        # Get workflow
        workflow = self.db.query(Workflow).filter(Workflow.id == workflow_id).first()
        if not workflow:
            raise ValueError(f"Workflow {workflow_id} not found")
        
        if not workflow.steps:
            raise ValueError("Workflow has no steps")
        
        # Create run record
        run = Run(
            workflow_id=workflow_id,
            status="running",
            started_at=datetime.utcnow()
        )
        self.db.add(run)
        self.db.commit()
        self.db.refresh(run)
        
        self.current_run = run
        self.step_outputs = {}
        
        logger.info(f"Starting workflow execution: {workflow.name} (Run ID: {run.id})")
        
        # Create step run records
        step_runs = []
        for step in sorted(workflow.steps, key=lambda s: s.order):
            step_run = StepRun(
                run_id=run.id,
                step_id=step.id,
                status="pending",
                logs="[]"
            )
            self.db.add(step_run)
            step_runs.append(step_run)
        
        self.db.commit()
        
        # Execute steps sequentially
        previous_output = ""
        all_passed = True
        
        for i, step in enumerate(sorted(workflow.steps, key=lambda s: s.order)):
            step_run = step_runs[i]
            
            try:
                success, output = await self._execute_step(
                    step, 
                    step_run, 
                    previous_output
                )
                
                if success:
                    previous_output = output
                    self.step_outputs[step.order] = output
                else:
                    all_passed = False
                    break
                    
            except Exception as e:
                logger.error(f"Step {step.order} failed with exception: {str(e)}")
                step_run.status = "failed"
                self._add_log(step_run, f"Exception: {str(e)}", "error")
                self.db.commit()
                all_passed = False
                break
        
        # Finalize run
        run.status = "success" if all_passed else "failed"
        run.finished_at = datetime.utcnow()
        self.db.commit()
        
        logger.info(f"Workflow execution completed: {run.status}")
        
        return run
    
    async def _execute_step(
        self, 
        step: Step, 
        step_run: StepRun, 
        previous_output: str
    ) -> tuple[bool, str]:
        """
        Execute a single step with retry logic.
        
        Returns:
            Tuple of (success: bool, output: str)
        """
        step_run.status = "running"
        step_run.started_at = datetime.utcnow()
        self._add_log(step_run, f"Starting Step {step.order}", "info")
        self.db.commit()
        
        # Prepare prompt with context
        prompt = context_manager.inject_context(
            step.prompt,
            previous_output,
            self.step_outputs
        )
        
        self._add_log(step_run, f"Using model: {step.model}", "info")
        
        attempt = 0
        max_attempts = step.max_retries + 1
        
        while attempt < max_attempts:
            attempt += 1
            step_run.retries = attempt - 1
            
            if attempt > 1:
                step_run.status = "retrying"
                self._add_log(step_run, f"Retry attempt {attempt - 1}/{step.max_retries}", "warning")
            
            self.db.commit()
            
            try:
                # Call LLM
                self._add_log(step_run, "Calling LLM API...", "info")
                result = await unbound_client.chat_completion(step.model, prompt)
                response = result["content"]
                
                step_run.llm_response = response
                self._add_log(
                    step_run, 
                    f"Received response ({len(response)} chars)", 
                    "success"
                )
                
                # Evaluate completion criteria
                passed, message = criteria_evaluator.evaluate(
                    step.completion_type,
                    step.completion_value,
                    response
                )
                
                if passed:
                    step_run.status = "passed"
                    step_run.finished_at = datetime.utcnow()
                    self._add_log(step_run, f"✓ Criteria passed: {message}", "success")
                    self.db.commit()
                    return True, response
                else:
                    self._add_log(step_run, f"✗ Criteria failed: {message}", "error")
                    
            except Exception as e:
                self._add_log(step_run, f"API Error: {str(e)}", "error")
            
            self.db.commit()
        
        # All retries exhausted
        step_run.status = "failed"
        step_run.finished_at = datetime.utcnow()
        self._add_log(
            step_run, 
            f"Step failed after {step.max_retries} retries", 
            "error"
        )
        self.db.commit()
        
        return False, ""
    
    def _add_log(self, step_run: StepRun, message: str, log_type: str = "info"):
        """Add a log entry to the step run."""
        logs = json.loads(step_run.logs or "[]")
        logs.append({
            "timestamp": datetime.utcnow().isoformat(),
            "message": message,
            "type": log_type
        })
        step_run.logs = json.dumps(logs)
