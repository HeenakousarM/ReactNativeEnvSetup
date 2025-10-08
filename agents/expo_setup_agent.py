"""
Expo Setup Agent for React Native Environment Setup
"""
import os
import time
import json
import platform
from typing import Dict, Any, List
from .base_agent import BaseAgent
from models import AgentResult, SetupRequest, SetupResult, SystemStatus

class ExpoSetupAgent(BaseAgent):
    """Agent responsible for setting up Expo development environment"""
    
    def __init__(self):
        super().__init__(
            name="Expo Setup Agent",
            description="Sets up Expo development environment for React Native"
        )
    
    def execute(self, context: Dict[str, Any]) -> AgentResult:
        """Execute Expo setup"""
        start_time = time.time()
        
        try:
            self.log("Starting Expo setup")
            
            # Get setup request from context
            setup_request = context.get("setup_request", {})
            system_info = context.get("system_info", {})
            os_name = system_info.get("operating_system", "unknown")
            
            # Install Expo CLI
            expo_cli_install = self.install_expo_cli()
            
            # Create new Expo project
            project_creation = self.create_expo_project(setup_request)
            
            # Install dependencies
            dependencies_install = self.install_dependencies(project_creation.get("project_path"))
            
            # Configure Expo settings
            expo_config = self.configure_expo_settings(project_creation.get("project_path"))
            
            # Validate setup
            setup_validation = self.validate_setup(project_creation.get("project_path"))
            
            result = {
                "expo_cli_install": expo_cli_install,
                "project_creation": project_creation,
                "dependencies_install": dependencies_install,
                "expo_config": expo_config,
                "setup_validation": setup_validation,
                "project_path": project_creation.get("project_path"),
                "next_steps": self.get_next_steps()
            }
            
            execution_time = time.time() - start_time
            
            return AgentResult(
                agent_name=self.name,
                task_id=context.get("task_id", "expo_setup"),
                success=True,
                result=result,
                execution_time=execution_time
            )
            
        except Exception as e:
            self.log(f"Expo setup failed: {str(e)}", "ERROR")
            return AgentResult(
                agent_name=self.name,
                task_id=context.get("task_id", "expo_setup"),
                success=False,
                result={},
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    def install_expo_cli(self) -> Dict[str, Any]:
        """Install Expo CLI globally"""
        self.log("Installing Expo CLI globally")
        
        # Install Expo CLI
        install_result = self.run_command("npm install -g @expo/cli")
        
        # Verify installation
        verify_result = self.run_command("npx expo --version")
        
        # Check if Expo CLI is working
        help_result = self.run_command("npx expo --help")
        
        return {
            "install_result": install_result,
            "verify_result": verify_result,
            "help_result": help_result,
            "success": install_result["success"] and verify_result["success"]
        }
    
    def create_expo_project(self, setup_request: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new Expo project"""
        project_name = setup_request.get("project_name", "MyExpoApp")
        target_directory = setup_request.get("target_directory", os.getcwd())
        
        self.log(f"Creating Expo project: {project_name}")
        
        # Create project directory
        project_path = os.path.join(target_directory, project_name)
        
        if os.path.exists(project_path):
            self.log(f"Project directory already exists: {project_path}", "WARNING")
            return {
                "success": False,
                "project_path": project_path,
                "error": "Project directory already exists"
            }
        
        # Create Expo project
        create_command = f"npx create-expo-app {project_name}"
        if target_directory != os.getcwd():
            create_command = f"cd {target_directory} && {create_command}"
        
        create_result = self.run_command(create_command)
        
        if create_result["success"]:
            self.log(f"Expo project created successfully at: {project_path}")
            return {
                "success": True,
                "project_path": project_path,
                "project_name": project_name
            }
        else:
            return {
                "success": False,
                "project_path": project_path,
                "error": create_result["stderr"]
            }
    
    def install_dependencies(self, project_path: str) -> Dict[str, Any]:
        """Install project dependencies"""
        if not project_path or not os.path.exists(project_path):
            return {
                "success": False,
                "error": "Project path not found"
            }
        
        self.log(f"Installing dependencies in: {project_path}")
        
        # Install npm dependencies
        npm_install_result = self.run_command(
            f"cd {project_path} && npm install",
            capture_output=True
        )
        
        # Install Expo development dependencies
        expo_install_result = self.run_command(
            f"cd {project_path} && npx expo install --fix",
            capture_output=True
        )
        
        return {
            "npm_install": npm_install_result,
            "expo_install": expo_install_result,
            "success": npm_install_result["success"]
        }
    
    def configure_expo_settings(self, project_path: str) -> Dict[str, Any]:
        """Configure Expo-specific settings"""
        if not project_path or not os.path.exists(project_path):
            return {"success": False, "error": "Project path not found"}
        
        self.log("Configuring Expo settings")
        
        # Check app.json/app.config.js
        app_config_path = os.path.join(project_path, "app.json")
        app_config_js_path = os.path.join(project_path, "app.config.js")
        
        config_exists = os.path.exists(app_config_path) or os.path.exists(app_config_js_path)
        
        # Check package.json for Expo dependencies
        package_json_path = os.path.join(project_path, "package.json")
        package_json_valid = False
        
        if os.path.exists(package_json_path):
            try:
                with open(package_json_path, 'r') as f:
                    package_data = json.load(f)
                    package_json_valid = "expo" in package_data.get("dependencies", {})
            except Exception as e:
                self.log(f"Error reading package.json: {str(e)}", "ERROR")
        
        # Check for Expo development tools
        expo_tools_result = self.run_command(
            f"cd {project_path} && npx expo doctor",
            capture_output=True
        )
        
        return {
            "success": config_exists and package_json_valid,
            "config_exists": config_exists,
            "package_json_valid": package_json_valid,
            "expo_tools": expo_tools_result
        }
    
    def validate_setup(self, project_path: str) -> Dict[str, Any]:
        """Validate the Expo setup"""
        if not project_path or not os.path.exists(project_path):
            return {"success": False, "error": "Project path not found"}
        
        self.log("Validating Expo setup")
        
        # Check if project structure is correct
        required_files = [
            "package.json",
            "app.json",
            "App.js"
        ]
        
        missing_files = []
        for file_path in required_files:
            full_path = os.path.join(project_path, file_path)
            if not os.path.exists(full_path):
                missing_files.append(file_path)
        
        # Check if Expo CLI is working in project
        expo_cli_result = self.run_command(
            f"cd {project_path} && npx expo --version",
            capture_output=True
        )
        
        # Check if project can be started
        start_check_result = self.run_command(
            f"cd {project_path} && npx expo doctor",
            capture_output=True
        )
        
        # Check for Expo Go compatibility
        expo_go_check = self.run_command(
            f"cd {project_path} && npx expo install --check",
            capture_output=True
        )
        
        return {
            "success": len(missing_files) == 0 and expo_cli_result["success"],
            "missing_files": missing_files,
            "expo_cli_check": expo_cli_result,
            "start_check": start_check_result,
            "expo_go_check": expo_go_check
        }
    
    def get_next_steps(self) -> List[str]:
        """Get next steps for the user"""
        return [
            "Install Expo Go app on your mobile device",
            "Run 'npx expo start' to start the development server",
            "Scan the QR code with Expo Go app to view your app",
            "Use 'npx expo start --tunnel' if you have network issues",
            "Run 'npx expo doctor' to check for any issues",
            "Consider using EAS Build for production builds",
            "Install additional Expo modules as needed for your project"
        ]
