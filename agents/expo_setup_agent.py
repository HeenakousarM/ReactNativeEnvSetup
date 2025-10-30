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
        """Create a new Expo project using official commands"""
        project_name = setup_request.get("project_name", "MyExpoApp")
        target_directory = setup_request.get("target_directory", os.getcwd())
        
        self.log(f"Creating Expo project: {project_name}")
        
        # Create project directory
        project_path = os.path.join(target_directory, project_name)
        
        if os.path.exists(project_path) and os.listdir(project_path):
            self.log(f"❌ Project directory '{project_path}' already exists and is not empty.")
            return {
                "success": False,
                "project_path": project_path,
                "error": "Project directory already exists"
            }
        
        # Pre-flight checks and optimizations
        self.log("🔧 Running pre-flight checks...")
        
        # Clear npm cache
        self.log("Clearing npm cache...")
        cache_result = self.run_command("npm cache clean --force", timeout=30)
        if cache_result["success"]:
            self.log("✅ npm cache cleared")
        else:
            self.log("⚠️ npm cache clear failed, continuing...")
        
        # Check npm registry
        self.log("Checking npm registry...")
        registry_result = self.run_command("npm config get registry", timeout=10)
        if registry_result["success"]:
            self.log(f"npm registry: {registry_result['stdout'].strip()}")
        
        # Method 1: Using create-expo-app with optimizations
        self.log("🚀 Method 1: Using create-expo-app with optimizations...")
        create_command1 = f"cd '{target_directory}' && npm_config_cache_min=3600 npx create-expo-app@latest {project_name} --yes"
        
        self.log(f"Running: {create_command1}")
        create_result1 = self.run_command(create_command1, timeout=120)  # 2 minutes
        
        if create_result1["success"] and os.path.exists(project_path):
            self.log(f"✅ Project created successfully using create-expo-app!")
            return {
                "success": True,
                "project_path": project_path,
                "project_name": project_name,
                "method": "create-expo-app"
            }
        else:
            self.log(f"❌ Method 1 failed: {create_result1.get('stderr', 'Unknown error')}")
        
        # Method 2: Using create-expo-app with blank template and optimizations
        self.log("🚀 Method 2: Using create-expo-app with blank template...")
        create_command2 = f"cd '{target_directory}' && npm_config_cache_min=3600 npx create-expo-app@latest {project_name} --template blank --yes"
        
        self.log(f"Running: {create_command2}")
        create_result2 = self.run_command(create_command2, timeout=120)  # 2 minutes
        
        if create_result2["success"] and os.path.exists(project_path):
            self.log(f"✅ Project created successfully with blank template!")
            return {
                "success": True,
                "project_path": project_path,
                "project_name": project_name,
                "method": "create-expo-app-blank"
            }
        else:
            self.log(f"❌ Method 2 failed: {create_result2.get('stderr', 'Unknown error')}")
        
        # Method 3: Using create-expo-app with tabs template and optimizations
        self.log("🚀 Method 3: Using create-expo-app with tabs template...")
        create_command3 = f"cd '{target_directory}' && npm_config_cache_min=3600 npx create-expo-app@latest {project_name} --template tabs --yes"
        
        self.log(f"Running: {create_command3}")
        create_result3 = self.run_command(create_command3, timeout=120)  # 2 minutes
        
        if create_result3["success"] and os.path.exists(project_path):
            self.log(f"✅ Project created successfully with tabs template!")
            return {
                "success": True,
                "project_path": project_path,
                "project_name": project_name,
                "method": "create-expo-app-tabs"
            }
        else:
            self.log(f"❌ Method 3 failed: {create_result3.get('stderr', 'Unknown error')}")
        
        # Method 4: Try with different npm registry
        self.log("🚀 Method 4: Trying with different npm registry...")
        create_command4 = f"cd '{target_directory}' && npm config set registry https://registry.npmjs.org/ && npx create-expo-app@latest {project_name} --yes"
        
        self.log(f"Running: {create_command4}")
        create_result4 = self.run_command(create_command4, timeout=120)  # 2 minutes
        
        if create_result4["success"] and os.path.exists(project_path):
            self.log(f"✅ Project created successfully with different registry!")
            return {
                "success": True,
                "project_path": project_path,
                "project_name": project_name,
                "method": "create-expo-app-registry"
            }
        else:
            self.log(f"❌ Method 4 failed: {create_result4.get('stderr', 'Unknown error')}")
        
        # All official methods failed
        self.log("❌ All official Expo commands failed!")
        self.log("❌ This project ONLY uses official Expo commands from React Native docs.")
        self.log("❌ Please check your environment and try again.")
        self.log("❌ Common issues:")
        self.log("   - Check internet connection")
        self.log("   - Ensure Node.js and npm are properly installed")
        self.log("   - Try running manually: npx create-expo-app@latest ProjectName")
        self.log("   - Check if there are any permission issues")
        self.log("   - Ensure you have enough disk space")
        self.log("   - Try: npm cache clean --force")
        self.log("   - Try: npm config set registry https://registry.npmjs.org/")
        self.log("   - Reference: https://reactnative.dev/docs/environment-setup#start-a-new-react-native-project-with-expo")
        
        return {
            "success": False,
            "project_path": project_path,
            "project_name": project_name,
            "error": "All official Expo commands failed. Please check your environment and try again."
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
