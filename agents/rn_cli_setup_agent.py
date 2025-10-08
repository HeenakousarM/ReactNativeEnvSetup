"""
React Native CLI Setup Agent for React Native Environment Setup
"""
import os
import time
import shutil
import platform
from typing import Dict, Any, List
from .base_agent import BaseAgent
from models import AgentResult, SetupRequest, SetupResult, SystemStatus

class RNCLISetupAgent(BaseAgent):
    """Agent responsible for setting up React Native CLI environment"""
    
    def __init__(self):
        super().__init__(
            name="React Native CLI Setup Agent",
            description="Sets up React Native CLI development environment"
        )
    
    def execute(self, context: Dict[str, Any]) -> AgentResult:
        """Execute React Native CLI setup"""
        start_time = time.time()
        
        try:
            self.log("Starting React Native CLI setup")
            
            # Get setup request from context
            setup_request = context.get("setup_request", {})
            system_info = context.get("system_info", {})
            os_name = system_info.get("operating_system", "unknown")
            
            # Install React Native CLI globally
            rn_cli_install = self.install_react_native_cli()
            
            # Create new React Native project
            project_creation = self.create_react_native_project(setup_request)
            
            # Install dependencies
            dependencies_install = self.install_dependencies(project_creation.get("project_path"))
            
            # Configure platform-specific settings
            platform_config = self.configure_platform_settings(os_name, project_creation.get("project_path"))
            
            # Validate setup
            setup_validation = self.validate_setup(project_creation.get("project_path"))
            
            result = {
                "rn_cli_install": rn_cli_install,
                "project_creation": project_creation,
                "dependencies_install": dependencies_install,
                "platform_config": platform_config,
                "setup_validation": setup_validation,
                "project_path": project_creation.get("project_path"),
                "next_steps": self.get_next_steps()
            }
            
            execution_time = time.time() - start_time
            
            return AgentResult(
                agent_name=self.name,
                task_id=context.get("task_id", "rn_cli_setup"),
                success=True,
                result=result,
                execution_time=execution_time
            )
            
        except Exception as e:
            self.log(f"React Native CLI setup failed: {str(e)}", "ERROR")
            return AgentResult(
                agent_name=self.name,
                task_id=context.get("task_id", "rn_cli_setup"),
                success=False,
                result={},
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    def install_react_native_cli(self) -> Dict[str, Any]:
        """Install React Native CLI globally"""
        self.log("Installing React Native CLI globally")
        
        # Uninstall old version if exists
        uninstall_result = self.run_command("npm uninstall -g react-native-cli")
        
        # Install new version
        install_result = self.run_command("npm install -g @react-native-community/cli")
        
        # Verify installation
        verify_result = self.run_command("npx react-native --version")
        
        return {
            "uninstall_result": uninstall_result,
            "install_result": install_result,
            "verify_result": verify_result,
            "success": install_result["success"] and verify_result["success"]
        }
    
    def create_react_native_project(self, setup_request: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new React Native project"""
        project_name = setup_request.get("project_name", "MyReactNativeApp")
        target_directory = setup_request.get("target_directory", os.getcwd())
        
        self.log(f"Creating React Native project: {project_name}")
        
        # Create project directory
        project_path = os.path.join(target_directory, project_name)
        
        if os.path.exists(project_path):
            self.log(f"Project directory already exists: {project_path}", "WARNING")
            return {
                "success": False,
                "project_path": project_path,
                "error": "Project directory already exists"
            }
        
        # Create React Native project
        create_command = f"npx react-native init {project_name}"
        if target_directory != os.getcwd():
            create_command = f"cd {target_directory} && {create_command}"
        
        create_result = self.run_command(create_command)
        
        if create_result["success"]:
            self.log(f"React Native project created successfully at: {project_path}")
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
        
        # Install iOS dependencies (macOS only)
        ios_install_result = {"success": True, "skipped": True}
        if os.name == "posix" and os.uname().sysname == "Darwin":
            ios_install_result = self.run_command(
                f"cd {project_path}/ios && pod install",
                capture_output=True
            )
        
        return {
            "npm_install": npm_install_result,
            "ios_install": ios_install_result,
            "success": npm_install_result["success"]
        }
    
    def configure_platform_settings(self, os_name: str, project_path: str) -> Dict[str, Any]:
        """Configure platform-specific settings"""
        if not project_path or not os.path.exists(project_path):
            return {"success": False, "error": "Project path not found"}
        
        self.log(f"Configuring platform settings for: {os_name}")
        
        config_results = {}
        
        # Configure Android settings
        android_config = self._configure_android_settings(project_path)
        config_results["android"] = android_config
        
        # Configure iOS settings (macOS only)
        if os_name == "mac":
            ios_config = self._configure_ios_settings(project_path)
            config_results["ios"] = ios_config
        
        return {
            "success": all(result.get("success", False) for result in config_results.values()),
            "configurations": config_results
        }
    
    def _configure_android_settings(self, project_path: str) -> Dict[str, Any]:
        """Configure Android-specific settings"""
        android_dir = os.path.join(project_path, "android")
        
        if not os.path.exists(android_dir):
            return {"success": False, "error": "Android directory not found"}
        
        # Check gradle wrapper
        gradle_wrapper_result = self.run_command(
            f"cd {android_dir} && ./gradlew --version",
            capture_output=True
        )
        
        # Check Android SDK
        android_sdk_result = self.run_command(
            f"cd {android_dir} && ./gradlew tasks",
            capture_output=True
        )
        
        return {
            "success": gradle_wrapper_result["success"],
            "gradle_wrapper": gradle_wrapper_result,
            "android_sdk": android_sdk_result
        }
    
    def _configure_ios_settings(self, project_path: str) -> Dict[str, Any]:
        """Configure iOS-specific settings"""
        ios_dir = os.path.join(project_path, "ios")
        
        if not os.path.exists(ios_dir):
            return {"success": False, "error": "iOS directory not found"}
        
        # Check Xcode project
        xcode_project_result = self.run_command(
            f"cd {ios_dir} && xcodebuild -list",
            capture_output=True
        )
        
        # Check CocoaPods
        pod_install_result = self.run_command(
            f"cd {ios_dir} && pod install",
            capture_output=True
        )
        
        return {
            "success": xcode_project_result["success"],
            "xcode_project": xcode_project_result,
            "pod_install": pod_install_result
        }
    
    def validate_setup(self, project_path: str) -> Dict[str, Any]:
        """Validate the React Native setup"""
        if not project_path or not os.path.exists(project_path):
            return {"success": False, "error": "Project path not found"}
        
        self.log("Validating React Native setup")
        
        # Check if project structure is correct
        required_files = [
            "package.json",
            "android/app/build.gradle",
            "ios/Podfile"
        ]
        
        missing_files = []
        for file_path in required_files:
            full_path = os.path.join(project_path, file_path)
            if not os.path.exists(full_path):
                missing_files.append(file_path)
        
        # Check if React Native CLI is working
        rn_cli_result = self.run_command(
            f"cd {project_path} && npx react-native --version",
            capture_output=True
        )
        
        # Check if project can be built
        build_check_result = self.run_command(
            f"cd {project_path} && npx react-native doctor",
            capture_output=True
        )
        
        return {
            "success": len(missing_files) == 0 and rn_cli_result["success"],
            "missing_files": missing_files,
            "rn_cli_check": rn_cli_result,
            "build_check": build_check_result
        }
    
    def get_next_steps(self) -> List[str]:
        """Get next steps for the user"""
        return [
            "Run 'npx react-native doctor' to check your environment",
            "For Android: Set up Android Studio and Android SDK",
            "For iOS: Open the .xcworkspace file in Xcode",
            "Run 'npx react-native run-android' to start Android development",
            "Run 'npx react-native run-ios' to start iOS development",
            "Install additional dependencies as needed for your project"
        ]
