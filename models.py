"""
Data models for the React Native Environment Setup Multi-Agent System
"""
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Literal
from enum import Enum

class OperatingSystem(str, Enum):
    WINDOWS = "windows"
    MAC = "mac"
    LINUX = "linux"

class SetupMethod(str, Enum):
    CLI = "cli"
    EXPO = "expo"

class SystemStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"

class RequirementStatus(BaseModel):
    """Status of a specific requirement"""
    name: str
    required: bool
    installed: bool
    version: Optional[str] = None
    status: SystemStatus = SystemStatus.PENDING
    error_message: Optional[str] = None

class SystemInfo(BaseModel):
    """System information and detected OS"""
    operating_system: OperatingSystem
    architecture: str
    platform: str
    python_version: str
    detected_os: str

class SetupRequest(BaseModel):
    """User's setup request"""
    operating_system: Optional[OperatingSystem] = None
    setup_method: SetupMethod
    project_name: Optional[str] = None
    target_directory: Optional[str] = None
    auto_install: bool = True
    verbose: bool = False

class SetupProgress(BaseModel):
    """Progress tracking for setup process"""
    current_step: str
    total_steps: int
    completed_steps: int
    progress_percentage: float
    status: SystemStatus
    requirements: List[RequirementStatus]
    errors: List[str] = []
    warnings: List[str] = []

class SetupResult(BaseModel):
    """Final result of the setup process"""
    success: bool
    setup_method: SetupMethod
    operating_system: OperatingSystem
    project_created: bool
    project_path: Optional[str] = None
    requirements_met: List[RequirementStatus]
    setup_time: float
    next_steps: List[str] = []
    troubleshooting: List[str] = []

class AgentTask(BaseModel):
    """Task for individual agents"""
    task_id: str
    agent_name: str
    description: str
    priority: int = 1
    dependencies: List[str] = []
    status: SystemStatus = SystemStatus.PENDING
    result: Optional[Dict] = None
    error: Optional[str] = None

class AgentResult(BaseModel):
    """Result from an agent execution"""
    agent_name: str
    task_id: str
    success: bool
    result: Dict
    execution_time: float
    error: Optional[str] = None
    recommendations: List[str] = []
