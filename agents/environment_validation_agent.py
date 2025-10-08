"""
Environment Validation Agent for React Native Environment Setup
"""
import time
import re
import os
from typing import Dict, Any, List
from .base_agent import BaseAgent
from models import AgentResult, RequirementStatus, SystemStatus, OperatingSystem

class EnvironmentValidationAgent(BaseAgent):
    """Agent responsible for validating the development environment"""
    
    def __init__(self):
        super().__init__(
            name="Environment Validation Agent",
            description="Validates and checks all required dependencies for React Native development"
        )
    
    def execute(self, context: Dict[str, Any]) -> AgentResult:
        """Execute environment validation"""
        start_time = time.time()
        
        try:
            self.log("Starting environment validation")
            
            # Get system info from context
            system_info = context.get("system_info", {})
            os_name = system_info.get("operating_system", "unknown")
            setup_method = context.get("setup_method", "cli")
            
            # Validate requirements based on setup method
            if setup_method == "cli":
                requirements = self.validate_cli_requirements(os_name)
            else:  # expo
                requirements = self.validate_expo_requirements(os_name)
            
            # Check environment variables
            env_vars = self.check_environment_variables(os_name)
            
            # Validate development tools
            dev_tools = self.validate_development_tools(os_name)
            
            # Generate recommendations
            recommendations = self.generate_recommendations(requirements, env_vars, dev_tools)
            
            result = {
                "requirements": [req.dict() for req in requirements],
                "environment_variables": env_vars,
                "development_tools": dev_tools,
                "recommendations": recommendations,
                "overall_status": self.get_overall_status(requirements)
            }
            
            execution_time = time.time() - start_time
            
            return AgentResult(
                agent_name=self.name,
                task_id=context.get("task_id", "env_validation"),
                success=True,
                result=result,
                execution_time=execution_time
            )
            
        except Exception as e:
            self.log(f"Environment validation failed: {str(e)}", "ERROR")
            return AgentResult(
                agent_name=self.name,
                task_id=context.get("task_id", "env_validation"),
                success=False,
                result={},
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    def validate_cli_requirements(self, os_name: str) -> List[RequirementStatus]:
        """Validate React Native CLI requirements"""
        requirements = []
        
        # Node.js validation
        node_req = self.check_requirement(
            "Node.js",
            "node --version",
            r"v(\d+)\.(\d+)\.(\d+)"
        )
        if node_req.installed:
            version_parts = node_req.version.split('.')
            major_version = int(version_parts[0].lstrip('v'))
            if major_version < 18:
                node_req.status = SystemStatus.FAILED
                node_req.error_message = "Node.js version 18+ required"
        requirements.append(node_req)
        
        # npm validation
        npm_req = self.check_requirement("npm", "npm --version")
        requirements.append(npm_req)
        
        # Java validation
        java_req = self.check_requirement(
            "Java",
            "java -version",
            r"(\d+)\.(\d+)\.(\d+)"
        )
        if java_req.installed:
            version_parts = java_req.version.split('.')
            major_version = int(version_parts[0])
            if major_version < 11:
                java_req.status = SystemStatus.FAILED
                java_req.error_message = "Java version 11+ required"
        requirements.append(java_req)
        
        # OS-specific requirements
        if os_name == "windows":
            requirements.extend(self._validate_windows_requirements())
        elif os_name == "mac":
            requirements.extend(self._validate_mac_requirements())
        elif os_name == "linux":
            requirements.extend(self._validate_linux_requirements())
        
        return requirements
    
    def validate_expo_requirements(self, os_name: str) -> List[RequirementStatus]:
        """Validate Expo requirements"""
        requirements = []
        
        # Node.js validation (same as CLI)
        node_req = self.check_requirement(
            "Node.js",
            "node --version",
            r"v(\d+)\.(\d+)\.(\d+)"
        )
        if node_req.installed:
            version_parts = node_req.version.split('.')
            major_version = int(version_parts[0].lstrip('v'))
            if major_version < 18:
                node_req.status = SystemStatus.FAILED
                node_req.error_message = "Node.js version 18+ required"
        requirements.append(node_req)
        
        # npm validation
        npm_req = self.check_requirement("npm", "npm --version")
        requirements.append(npm_req)
        
        # Expo CLI validation
        expo_req = self.check_requirement("Expo CLI", "npx expo --version")
        if not expo_req.installed:
            # Try to install Expo CLI
            install_result = self.run_command("npm install -g @expo/cli")
            if install_result["success"]:
                expo_req.installed = True
                expo_req.status = SystemStatus.COMPLETED
            else:
                expo_req.status = SystemStatus.FAILED
                expo_req.error_message = "Failed to install Expo CLI"
        requirements.append(expo_req)
        
        return requirements
    
    def _validate_windows_requirements(self) -> List[RequirementStatus]:
        """Validate Windows-specific requirements"""
        requirements = []
        
        # Android Studio
        android_studio_req = self.check_requirement(
            "Android Studio",
            "where android-studio",
            capture_output=True
        )
        if not android_studio_req.installed:
            # Check common installation paths
            common_paths = [
                "C:\\Program Files\\Android\\Android Studio",
                "C:\\Users\\{username}\\AppData\\Local\\Android\\Sdk"
            ]
            for path in common_paths:
                if os.path.exists(path):
                    android_studio_req.installed = True
                    android_studio_req.status = SystemStatus.COMPLETED
                    break
        requirements.append(android_studio_req)
        
        # Visual Studio Build Tools
        vs_build_req = self.check_requirement(
            "Visual Studio Build Tools",
            "where msbuild"
        )
        requirements.append(vs_build_req)
        
        return requirements
    
    def _validate_mac_requirements(self) -> List[RequirementStatus]:
        """Validate macOS-specific requirements"""
        requirements = []
        
        # Xcode
        xcode_req = self.check_requirement("Xcode", "xcodebuild -version")
        requirements.append(xcode_req)
        
        # Xcode Command Line Tools
        xcode_cli_req = self.check_requirement(
            "Xcode Command Line Tools",
            "xcode-select --version"
        )
        requirements.append(xcode_cli_req)
        
        # CocoaPods
        cocoapods_req = self.check_requirement("CocoaPods", "pod --version")
        requirements.append(cocoapods_req)
        
        # Android Studio
        android_studio_req = self.check_requirement(
            "Android Studio",
            "ls /Applications/Android\\ Studio.app"
        )
        requirements.append(android_studio_req)
        
        return requirements
    
    def _validate_linux_requirements(self) -> List[RequirementStatus]:
        """Validate Linux-specific requirements"""
        requirements = []
        
        # Build tools
        build_essential_req = self.check_requirement(
            "Build Essential",
            "gcc --version"
        )
        requirements.append(build_essential_req)
        
        # Make
        make_req = self.check_requirement("Make", "make --version")
        requirements.append(make_req)
        
        # Android Studio
        android_studio_req = self.check_requirement(
            "Android Studio",
            "which android-studio"
        )
        requirements.append(android_studio_req)
        
        return requirements
    
    def check_environment_variables(self, os_name: str) -> Dict[str, Any]:
        """Check important environment variables"""
        env_vars = {
            "ANDROID_HOME": os.environ.get("ANDROID_HOME"),
            "ANDROID_SDK_ROOT": os.environ.get("ANDROID_SDK_ROOT"),
            "JAVA_HOME": os.environ.get("JAVA_HOME"),
            "PATH": os.environ.get("PATH", ""),
            "NODE_PATH": os.environ.get("NODE_PATH")
        }
        
        # Check if Android SDK is in PATH
        android_sdk_in_path = False
        if env_vars["PATH"]:
            android_sdk_in_path = "android" in env_vars["PATH"].lower()
        
        env_vars["android_sdk_in_path"] = android_sdk_in_path
        
        return env_vars
    
    def validate_development_tools(self, os_name: str) -> Dict[str, Any]:
        """Validate development tools and IDEs"""
        tools = {}
        
        # VS Code
        vscode_result = self.run_command("code --version", capture_output=True)
        tools["vscode"] = {
            "installed": vscode_result["success"],
            "version": vscode_result["stdout"].strip() if vscode_result["success"] else None
        }
        
        # Git
        git_result = self.run_command("git --version", capture_output=True)
        tools["git"] = {
            "installed": git_result["success"],
            "version": git_result["stdout"].strip() if git_result["success"] else None
        }
        
        # Package managers
        if os_name == "mac":
            brew_result = self.run_command("brew --version", capture_output=True)
            tools["homebrew"] = {
                "installed": brew_result["success"],
                "version": brew_result["stdout"].strip() if brew_result["success"] else None
            }
        
        return tools
    
    def generate_recommendations(self, requirements: List[RequirementStatus], 
                               env_vars: Dict[str, Any], 
                               dev_tools: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on validation results"""
        recommendations = []
        
        # Check failed requirements
        failed_reqs = [req for req in requirements if req.status == SystemStatus.FAILED]
        for req in failed_reqs:
            recommendations.append(f"Install or update {req.name}: {req.error_message}")
        
        # Check missing environment variables
        if not env_vars["ANDROID_HOME"] and not env_vars["ANDROID_SDK_ROOT"]:
            recommendations.append("Set ANDROID_HOME environment variable")
        
        if not env_vars["JAVA_HOME"]:
            recommendations.append("Set JAVA_HOME environment variable")
        
        # Check development tools
        if not dev_tools["vscode"]["installed"]:
            recommendations.append("Install Visual Studio Code for better development experience")
        
        if not dev_tools["git"]["installed"]:
            recommendations.append("Install Git for version control")
        
        return recommendations
    
    def get_overall_status(self, requirements: List[RequirementStatus]) -> str:
        """Get overall status of the environment"""
        failed_count = len([req for req in requirements if req.status == SystemStatus.FAILED])
        total_count = len(requirements)
        
        if failed_count == 0:
            return "READY"
        elif failed_count < total_count:
            return "PARTIAL"
        else:
            return "NOT_READY"
