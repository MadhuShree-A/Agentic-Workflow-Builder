import logging
import sys
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger("workflow_builder")

class ExecutionLogger:
    """Logger for workflow executions with structured output."""
    
    @staticmethod
    def log_workflow_start(workflow_name: str, run_id: int):
        logger.info(f"{'='*50}")
        logger.info(f"WORKFLOW START: {workflow_name}")
        logger.info(f"Run ID: {run_id}")
        logger.info(f"{'='*50}")
    
    @staticmethod
    def log_workflow_end(workflow_name: str, status: str, duration: float):
        logger.info(f"{'='*50}")
        logger.info(f"WORKFLOW END: {workflow_name}")
        logger.info(f"Status: {status.upper()}")
        logger.info(f"Duration: {duration:.2f}s")
        logger.info(f"{'='*50}")
    
    @staticmethod
    def log_step_start(step_order: int, model: str):
        logger.info(f"--- Step {step_order} ---")
        logger.info(f"Model: {model}")
    
    @staticmethod
    def log_step_result(step_order: int, status: str, retries: int):
        status_emoji = "✓" if status == "passed" else "✗"
        logger.info(f"Step {step_order}: {status_emoji} {status.upper()} (retries: {retries})")
    
    @staticmethod
    def log_api_call(model: str):
        logger.info(f"Calling Unbound API ({model})...")
    
    @staticmethod
    def log_api_response(chars: int):
        logger.info(f"Received response: {chars} characters")
    
    @staticmethod
    def log_criteria_result(passed: bool, message: str):
        prefix = "PASS" if passed else "FAIL"
        logger.info(f"Criteria [{prefix}]: {message}")

execution_logger = ExecutionLogger()
