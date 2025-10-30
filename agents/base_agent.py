"""
Base agent class for the React Native Environment Setup Multi-Agent System
"""
import os
import sys
import platform
import subprocess
import time
from typing import Dict, List, Optional, Any
from abc import ABC, abstractmethod
from crewai import Agent, Task, Crew
from google.generativeai import GenerativeModel
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn

from config import Config
from models import (
    SystemInfo, SetupRequest, SetupProgress, SetupResult, 
    AgentTask, AgentResult, SystemStatus, RequirementStatus
)

console = Console()

class BaseAgent(ABC):
    """Base class for all agents in the system"""
    
    def __init__(self, name: str, description: str, model: str = None):
        self.name = name
        self.description = description
        self.model = model or Config.GEMINI_MODEL
        self.llm = GenerativeModel(self.model)
        self.console = Console()
        self.results = []
        
    @abstractmethod
    def execute(self, context: Dict[str, Any]) -> AgentResult:
        """Execute the agent's main task"""
        pass
    
    def log(self, message: str, level: str = "INFO"):
        """Log messages with formatting"""
        timestamp = time.strftime("%H:%M:%S")
        self.console.print(f"[{timestamp}] [{level}] {self.name}: {message}")
    
    def run_command(self, command: str, capture_output: bool = True, timeout: int = None) -> Dict[str, Any]:
        """Run a system command and return results"""
        try:
            self.log(f"Running command: {command}")
            
            # For React Native commands, use 30-second timeout
            if "react-native" in command or ("npx" in command and "react-native" in command):
                self.log("Running React Native command with 30-second timeout")
                result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=capture_output,
                    text=True,
                    timeout=30  # 30 second timeout for React Native commands
                )
            # For Expo commands, use 60-second timeout (as per official docs)
            elif "expo" in command or ("npx" in command and "expo" in command):
                self.log("Running Expo command with 60-second timeout")
                result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=capture_output,
                    text=True,
                    timeout=60  # 60 second timeout for Expo commands
                )
            else:
                result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=capture_output,
                    text=True,
                    timeout=timeout or 300  # 5 minute timeout for other commands
                )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
        except subprocess.TimeoutExpired:
            self.log(f"Command timed out: {command}", "ERROR")
            return {
                "success": False,
                "stdout": "",
                "stderr": "Command timed out",
                "returncode": -1
            }
        except Exception as e:
            self.log(f"Command failed: {str(e)}", "ERROR")
            return {
                "success": False,
                "stdout": "",
                "stderr": str(e),
                "returncode": -1
            }
    
    def check_requirement(self, name: str, command: str, version_pattern: str = None) -> RequirementStatus:
        """Check if a requirement is installed and get version"""
        result = self.run_command(command)
        
        if result["success"]:
            version = self.extract_version(result["stdout"], version_pattern)
            return RequirementStatus(
                name=name,
                required=True,
                installed=True,
                version=version,
                status=SystemStatus.COMPLETED
            )
        else:
            return RequirementStatus(
                name=name,
                required=True,
                installed=False,
                status=SystemStatus.FAILED,
                error_message=result["stderr"]
            )
    
    def extract_version(self, output: str, pattern: str = None) -> Optional[str]:
        """Extract version from command output"""
        if not pattern:
            # Simple version extraction
            import re
            version_match = re.search(r'(\d+\.\d+\.\d+)', output)
            return version_match.group(1) if version_match else None
        
        import re
        version_match = re.search(pattern, output)
        return version_match.group(0) if version_match else None
    
    def get_system_info(self) -> SystemInfo:
        """Get current system information"""
        return SystemInfo(
            operating_system=self.detect_os(),
            architecture=platform.machine(),
            platform=platform.platform(),
            python_version=platform.python_version(),
            detected_os=platform.system().lower()
        )
    
    def detect_os(self) -> str:
        """Detect the operating system"""
        system = platform.system().lower()
        if system == "windows":
            return "windows"
        elif system == "darwin":
            return "mac"
        elif system == "linux":
            return "linux"
        else:
            return "unknown"
    
    def create_crew_agent(self, role: str, goal: str, backstory: str) -> Agent:
        """Create a CrewAI agent"""
        return Agent(
            role=role,
            goal=goal,
            backstory=backstory,
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
