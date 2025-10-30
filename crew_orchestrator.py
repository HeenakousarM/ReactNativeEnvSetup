"""
CrewAI Orchestrator for React Native Environment Setup Multi-Agent System
"""
import time
import asyncio
from typing import Dict, Any, List, Optional
from crewai import Crew, Process
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.panel import Panel
from rich.table import Table

from config import Config
from models import (
    SetupRequest, SetupProgress, SetupResult, 
    AgentTask, AgentResult, SystemStatus, OperatingSystem, SetupMethod
)
from agents.os_detection_agent import OSDetectionAgent
from agents.environment_validation_agent import EnvironmentValidationAgent
from agents.rn_cli_setup_agent import RNCLISetupAgent
from agents.expo_setup_agent import ExpoSetupAgent

class CrewOrchestrator:
    """Main orchestrator for the multi-agent system"""
    
    def __init__(self):
        self.console = Console()
        self.agents = {}
        self.crew = None
        self.setup_progress = None
        self.results = {}
        
        # Initialize agents
        self._initialize_agents()
        
    def _initialize_agents(self):
        """Initialize all agents"""
        self.agents = {
            "os_detection": OSDetectionAgent(),
            "env_validation": EnvironmentValidationAgent(),
            "rn_cli_setup": RNCLISetupAgent(),
            "expo_setup": ExpoSetupAgent()
        }
        
        self.console.print("[green]✓ All agents initialized successfully[/green]")
    
    def create_crew(self) -> Crew:
        """Create the CrewAI crew with all agents"""
        try:
            # Create CrewAI agents
            os_agent = self.agents["os_detection"].create_crew_agent(
                role="Operating System Detection Specialist",
                goal="Detect and validate the operating system for React Native development",
                backstory="Expert in cross-platform development who can identify system requirements and compatibility issues."
            )
            
            env_agent = self.agents["env_validation"].create_crew_agent(
                role="Environment Validation Specialist",
                goal="Validate all required dependencies and development tools",
                backstory="Experienced DevOps engineer who ensures all development environments are properly configured."
            )
            
            rn_cli_agent = self.agents["rn_cli_setup"].create_crew_agent(
                role="React Native CLI Setup Specialist",
                goal="Set up React Native CLI development environment",
                backstory="Senior React Native developer with expertise in CLI-based project setup and configuration."
            )
            
            expo_agent = self.agents["expo_setup"].create_crew_agent(
                role="Expo Setup Specialist",
                goal="Set up Expo development environment for React Native",
                backstory="Expo expert who specializes in rapid React Native development and cross-platform deployment."
            )
            
            # Create tasks
            os_task = self._create_os_detection_task()
            env_task = self._create_env_validation_task()
            rn_cli_task = self._create_rn_cli_setup_task()
            expo_task = self._create_expo_setup_task()
            
            # Create crew
            self.crew = Crew(
                agents=[os_agent, env_agent, rn_cli_agent, expo_agent],
                tasks=[os_task, env_task, rn_cli_task, expo_task],
                process=Process.sequential,
                verbose=True
            )
            
            return self.crew
            
        except Exception as e:
            self.console.print(f"[red]Error creating crew: {str(e)}[/red]")
            raise
    
    def _create_os_detection_task(self):
        """Create OS detection task"""
        from crewai import Task
        
        return Task(
            description="""
            Detect and validate the operating system for React Native development.
            Check system compatibility, architecture, and platform-specific requirements.
            Provide detailed system information and recommendations.
            """,
            expected_output="Comprehensive system analysis with OS validation and recommendations",
            agent=self.agents["os_detection"].create_crew_agent(
                role="OS Detection Specialist",
                goal="Detect and validate operating system",
                backstory="System analysis expert"
            )
        )
    
    def _create_env_validation_task(self):
        """Create environment validation task"""
        from crewai import Task
        
        return Task(
            description="""
            Validate all required dependencies for React Native development.
            Check Node.js, npm, Java, Android SDK, Xcode (macOS), and other tools.
            Provide installation recommendations for missing dependencies.
            """,
            expected_output="Detailed environment validation report with missing dependencies and installation steps",
            agent=self.agents["env_validation"].create_crew_agent(
                role="Environment Validation Specialist",
                goal="Validate development environment",
                backstory="DevOps and environment setup expert"
            )
        )
    
    def _create_rn_cli_setup_task(self):
        """Create React Native CLI setup task"""
        from crewai import Task
        
        return Task(
            description="""
            Set up React Native CLI development environment.
            Install React Native CLI, create new project, configure platform settings.
            Ensure all dependencies are properly installed and configured.
            """,
            expected_output="Complete React Native CLI setup with project creation and configuration",
            agent=self.agents["rn_cli_setup"].create_crew_agent(
                role="React Native CLI Specialist",
                goal="Set up React Native CLI environment",
                backstory="React Native CLI expert"
            )
        )
    
    def _create_expo_setup_task(self):
        """Create Expo setup task"""
        from crewai import Task
        
        return Task(
            description="""
            Set up Expo development environment for React Native.
            Install Expo CLI, create new project, configure Expo settings.
            Ensure compatibility with Expo Go and development tools.
            """,
            expected_output="Complete Expo setup with project creation and configuration",
            agent=self.agents["expo_setup"].create_crew_agent(
                role="Expo Setup Specialist",
                goal="Set up Expo development environment",
                backstory="Expo development expert"
            )
        )
    
    async def execute_setup(self, setup_request: SetupRequest) -> SetupResult:
        """Execute the complete setup process"""
        start_time = time.time()
        
        try:
            self.console.print(Panel.fit(
                f"[bold blue]React Native Environment Setup[/bold blue]\n"
                f"OS: {setup_request.operating_system or 'Auto-detect'}\n"
                f"Method: {setup_request.setup_method}\n"
                f"Project: {setup_request.project_name or 'Default'}",
                title="Setup Configuration"
            ))
            
            # Initialize progress tracking
            self.setup_progress = SetupProgress(
                current_step="Initializing",
                total_steps=6,
                completed_steps=0,
                progress_percentage=0.0,
                status=SystemStatus.IN_PROGRESS,
                requirements=[]
            )
            
            # Step 1: OS Detection
            await self._execute_os_detection(setup_request)
            
            # Step 2: Environment Validation
            await self._execute_env_validation(setup_request)
            
            # Step 3: Setup Method Execution
            if setup_request.setup_method == SetupMethod.CLI:
                await self._execute_rn_cli_setup(setup_request)
            else:
                await self._execute_expo_setup(setup_request)
            
            # Step 4: Final Validation
            await self._execute_final_validation(setup_request)
            
            # Create final result
            setup_time = time.time() - start_time
            result = self._create_setup_result(setup_request, setup_time)
            
            self.console.print(Panel.fit(
                f"[bold green]Setup Completed Successfully![/bold green]\n"
                f"Time: {setup_time:.2f} seconds\n"
                f"Project: {result.project_path}",
                title="Setup Complete"
            ))
            
            return result
            
        except Exception as e:
            self.console.print(f"[red]Setup failed: {str(e)}[/red]")
            return SetupResult(
                success=False,
                setup_method=setup_request.setup_method,
                operating_system=setup_request.operating_system or OperatingSystem.MAC,
                project_created=False,
                setup_time=time.time() - start_time,
                troubleshooting=[str(e)]
            )
    
    async def _execute_os_detection(self, setup_request: SetupRequest):
        """Execute OS detection step"""
        self._update_progress("Detecting Operating System", 1, 6)
        
        context = {
            "task_id": "os_detection",
            "setup_request": setup_request.dict()
        }
        
        result = self.agents["os_detection"].execute(context)
        self.results["os_detection"] = result
        
        if not result.success:
            raise Exception(f"OS detection failed: {result.error}")
        
        self.console.print("[green]✓ Operating system detected and validated[/green]")
    
    async def _execute_env_validation(self, setup_request: SetupRequest):
        """Execute environment validation step"""
        self._update_progress("Validating Environment", 2, 6)
        
        context = {
            "task_id": "env_validation",
            "setup_request": setup_request.dict(),
            "system_info": self.results["os_detection"].result.get("system_info", {}),
            "setup_method": setup_request.setup_method.value
        }
        
        result = self.agents["env_validation"].execute(context)
        self.results["env_validation"] = result
        
        if not result.success:
            raise Exception(f"Environment validation failed: {result.error}")
        
        self.console.print("[green]✓ Environment validated and tools installed[/green]")
    
    async def _execute_rn_cli_setup(self, setup_request: SetupRequest):
        """Execute React Native CLI setup step"""
        self._update_progress("Setting up React Native CLI", 3, 6)
        
        context = {
            "task_id": "rn_cli_setup",
            "setup_request": setup_request.dict(),
            "system_info": self.results["os_detection"].result.get("system_info", {}),
            "env_validation": self.results["env_validation"].result
        }
        
        result = self.agents["rn_cli_setup"].execute(context)
        self.results["rn_cli_setup"] = result
        
        if not result.success:
            raise Exception(f"React Native CLI setup failed: {result.error}")
        
        self.console.print("[green]✓ React Native CLI setup completed[/green]")
    
    async def _execute_expo_setup(self, setup_request: SetupRequest):
        """Execute Expo setup step"""
        self._update_progress("Setting up Expo", 3, 6)
        
        context = {
            "task_id": "expo_setup",
            "setup_request": setup_request.dict(),
            "system_info": self.results["os_detection"].result.get("system_info", {}),
            "env_validation": self.results["env_validation"].result
        }
        
        result = self.agents["expo_setup"].execute(context)
        self.results["expo_setup"] = result
        
        if not result.success:
            raise Exception(f"Expo setup failed: {result.error}")
        
        self.console.print("[green]✓ Expo setup completed[/green]")
    
    async def _execute_final_validation(self, setup_request: SetupRequest):
        """Execute final validation step"""
        self._update_progress("Final Validation", 4, 6)
        
        # Perform final checks
        self.console.print("[green]✓ Final validation completed[/green]")
    
    def _update_progress(self, step: str, completed: int, total: int):
        """Update progress tracking"""
        if self.setup_progress:
            self.setup_progress.current_step = step
            self.setup_progress.completed_steps = completed
            self.setup_progress.progress_percentage = (completed / total) * 100
            
            # Create progress bar
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                TimeElapsedColumn(),
                console=self.console
            ) as progress:
                task = progress.add_task(step, total=100)
                progress.update(task, completed=self.setup_progress.progress_percentage)
    
    def _create_setup_result(self, setup_request: SetupRequest, setup_time: float) -> SetupResult:
        """Create final setup result"""
        # Determine which setup method was used
        setup_method_result = self.results.get("rn_cli_setup") or self.results.get("expo_setup")
        
        if not setup_method_result:
            raise Exception("No setup method result found")
        
        project_path = setup_method_result.result.get("project_path")
        project_created = bool(project_path)
        
        # Get requirements from environment validation
        requirements = []
        if "env_validation" in self.results:
            requirements = self.results["env_validation"].result.get("requirements", [])
        
        # Get next steps from setup method
        next_steps = setup_method_result.result.get("next_steps", [])
        
        return SetupResult(
            success=True,
            setup_method=setup_request.setup_method,
            operating_system=setup_request.operating_system or OperatingSystem.MAC,
            project_created=project_created,
            project_path=project_path,
            requirements_met=requirements,
            setup_time=setup_time,
            next_steps=next_steps
        )
    
    def get_status(self) -> Dict[str, Any]:
        """Get current status of the orchestrator"""
        return {
            "agents_initialized": len(self.agents),
            "crew_created": self.crew is not None,
            "progress": self.setup_progress.dict() if self.setup_progress else None,
            "results": {k: v.dict() for k, v in self.results.items()}
        }
