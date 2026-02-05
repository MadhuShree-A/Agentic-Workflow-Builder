from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import Base

class RunStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"

class StepStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    RETRYING = "retrying"

class CompletionType(str, enum.Enum):
    CONTAINS = "contains"
    REGEX = "regex"
    JSON = "json"
    LLM_JUDGE = "llm_judge"

class Workflow(Base):
    __tablename__ = "workflows"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    steps = relationship("Step", back_populates="workflow", cascade="all, delete-orphan", order_by="Step.order")
    runs = relationship("Run", back_populates="workflow", cascade="all, delete-orphan")

class Step(Base):
    __tablename__ = "steps"
    
    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=False)
    order = Column(Integer, nullable=False)
    model = Column(String(100), nullable=False, default="kimi-k2p5")
    prompt = Column(Text, nullable=False)
    completion_type = Column(String(50), default="contains")
    completion_value = Column(String(500), default="")
    max_retries = Column(Integer, default=3)
    
    workflow = relationship("Workflow", back_populates="steps")
    step_runs = relationship("StepRun", back_populates="step", cascade="all, delete-orphan")

class Run(Base):
    __tablename__ = "runs"
    
    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=False)
    status = Column(String(50), default="pending")
    started_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)
    
    workflow = relationship("Workflow", back_populates="runs")
    step_runs = relationship("StepRun", back_populates="run", cascade="all, delete-orphan", order_by="StepRun.id")

class StepRun(Base):
    __tablename__ = "step_runs"
    
    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("runs.id"), nullable=False)
    step_id = Column(Integer, ForeignKey("steps.id"), nullable=False)
    status = Column(String(50), default="pending")
    retries = Column(Integer, default=0)
    llm_response = Column(Text, nullable=True)
    logs = Column(Text, default="[]")
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)
    
    run = relationship("Run", back_populates="step_runs")
    step = relationship("Step", back_populates="step_runs")
