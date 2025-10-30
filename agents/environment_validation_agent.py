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
        """Execute environment validation and auto-install missing tools"""
        start_time = time.time()
        
        try:
            self.log("Starting environment validation")
            
            # Get system info from context
            system_info = context.get("system_info", {})
            # Handle both dict and object formats
            if isinstance(system_info, dict):
                os_name = system_info.get("operating_system", "unknown")
            else:
                os_name = getattr(system_info, "operating_system", "unknown")
            setup_method = context.get("setup_method", "cli")
            setup_request = context.get("setup_request", {})
            auto_install = setup_request.get("auto_install", False)
            
            # Validate requirements based on setup method
            if setup_method == "cli":
                requirements = self.validate_cli_requirements(os_name)
            else:  # expo
                requirements = self.validate_expo_requirements(os_name)
            
            # Auto-install missing tools if enabled
            if auto_install:
                self.log("Auto-install enabled, installing missing tools...")
                requirements = self.auto_install_missing_tools(requirements, os_name)
            
            # Configure environment variables
            env_config = self.configure_environment_variables(os_name)
            
            # Check environment variables
            env_vars = self.check_environment_variables(os_name)
            
            # Validate development tools
            dev_tools = self.validate_development_tools(os_name)
            
            # Generate recommendations
            recommendations = self.generate_recommendations(requirements, env_vars, dev_tools, os_name)
            
            result = {
                "requirements": [req.dict() for req in requirements],
                "environment_variables": env_vars,
                "environment_configuration": env_config,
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
                               dev_tools: Dict[str, Any], 
                               os_name: str = "unknown") -> List[str]:
        """Generate recommendations based on validation results"""
        recommendations = []
        
        # Check failed requirements
        failed_reqs = [req for req in requirements if req.status == SystemStatus.FAILED]
        for req in failed_reqs:
            recommendations.append(f"Install or update {req.name}: {req.error_message}")
        
        # Add environment setup instructions
        env_instructions = self.generate_environment_setup_instructions(os_name)
        recommendations.extend(env_instructions)
        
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
    
    def auto_install_missing_tools(self, requirements: List[RequirementStatus], os_name: str) -> List[RequirementStatus]:
        """Auto-install missing tools based on OS"""
        self.log("Starting auto-installation of missing tools...")
        
        for req in requirements:
            if not req.installed and req.required:
                self.log(f"Installing missing tool: {req.name}")
                
                if req.name == "Node.js":
                    req = self.install_nodejs(req, os_name)
                elif req.name == "npm":
                    req = self.install_npm(req, os_name)
                elif req.name == "Java":
                    req = self.install_java(req, os_name)
                elif req.name == "Android SDK":
                    req = self.install_android_sdk(req, os_name)
                elif req.name == "Android Studio":
                    req = self.install_android_sdk(req, os_name)
                elif req.name == "Xcode":
                    req = self.install_xcode(req, os_name)
                elif req.name == "Xcode Command Line Tools":
                    req = self.install_xcode_tools(req, os_name)
                elif req.name == "CocoaPods":
                    req = self.install_cocoapods(req, os_name)
                elif req.name == "Expo CLI":
                    req = self.install_expo_cli(req, os_name)
        
        return requirements
    
    def install_nodejs(self, req: RequirementStatus, os_name: str) -> RequirementStatus:
        """Install Node.js based on OS"""
        self.log(f"Installing Node.js on {os_name}")
        
        if os_name == "mac":
            # Use Homebrew if available, otherwise download installer
            brew_result = self.run_command("which brew", capture_output=True)
            if brew_result["success"]:
                install_result = self.run_command("brew install node", capture_output=True)
                if install_result["success"]:
                    req.installed = True
                    req.status = SystemStatus.COMPLETED
                    self.log("Node.js installed successfully via Homebrew")
                else:
                    self.log(f"Homebrew installation failed: {install_result['stderr']}")
            else:
                self.log("Homebrew not found, please install Node.js manually from nodejs.org")
        elif os_name == "windows":
            # Try winget first, then chocolatey, then manual
            winget_result = self.run_command("winget install OpenJS.NodeJS", capture_output=True)
            if winget_result["success"]:
                req.installed = True
                req.status = SystemStatus.COMPLETED
                self.log("Node.js installed successfully via winget")
            else:
                self.log("winget installation failed, please install Node.js manually from nodejs.org")
        elif os_name == "linux":
            # Use NodeSource repository
            install_script = "curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -"
            script_result = self.run_command(install_script, capture_output=True)
            if script_result["success"]:
                install_result = self.run_command("sudo apt-get install -y nodejs", capture_output=True)
                if install_result["success"]:
                    req.installed = True
                    req.status = SystemStatus.COMPLETED
                    self.log("Node.js installed successfully via NodeSource")
                else:
                    self.log(f"Node.js installation failed: {install_result['stderr']}")
            else:
                self.log("NodeSource script failed, please install Node.js manually")
        
        return req
    
    def install_npm(self, req: RequirementStatus, os_name: str) -> RequirementStatus:
        """Install npm (usually comes with Node.js)"""
        self.log("Installing npm...")
        
        # npm usually comes with Node.js, but let's try to update it
        update_result = self.run_command("npm install -g npm@latest", capture_output=True)
        if update_result["success"]:
            req.installed = True
            req.status = SystemStatus.COMPLETED
            self.log("npm updated successfully")
        else:
            self.log("npm update failed, but it might already be installed with Node.js")
            # Check if npm is actually available
            check_result = self.run_command("npm --version", capture_output=True)
            if check_result["success"]:
                req.installed = True
                req.status = SystemStatus.COMPLETED
                req.version = check_result["stdout"].strip()
                self.log("npm is already available")
        
        return req
    
    def install_java(self, req: RequirementStatus, os_name: str) -> RequirementStatus:
        """Install Java based on OS"""
        self.log(f"Installing Java on {os_name}")
        
        if os_name == "mac":
            brew_result = self.run_command("which brew", capture_output=True)
            if brew_result["success"]:
                install_result = self.run_command("brew install openjdk@17", capture_output=True)
                if install_result["success"]:
                    req.installed = True
                    req.status = SystemStatus.COMPLETED
                    self.log("Java installed successfully via Homebrew")
                else:
                    self.log(f"Homebrew Java installation failed: {install_result['stderr']}")
            else:
                self.log("Homebrew not found, please install Java manually from adoptium.net")
        elif os_name == "windows":
            winget_result = self.run_command("winget install EclipseAdoptium.Temurin.17.JDK", capture_output=True)
            if winget_result["success"]:
                req.installed = True
                req.status = SystemStatus.COMPLETED
                self.log("Java installed successfully via winget")
            else:
                self.log("winget installation failed, please install Java manually from adoptium.net")
        elif os_name == "linux":
            install_result = self.run_command("sudo apt-get update && sudo apt-get install -y openjdk-17-jdk", capture_output=True)
            if install_result["success"]:
                req.installed = True
                req.status = SystemStatus.COMPLETED
                self.log("Java installed successfully via apt")
            else:
                self.log(f"Java installation failed: {install_result['stderr']}")
        
        return req
    
    def install_android_sdk(self, req: RequirementStatus, os_name: str) -> RequirementStatus:
        """Install Android SDK and Android Studio"""
        self.log("Installing Android SDK and Android Studio...")
        
        if os_name == "mac":
            # First try to install Android Studio
            brew_result = self.run_command("which brew", capture_output=True)
            if brew_result["success"]:
                self.log("Installing Android Studio via Homebrew...")
                install_result = self.run_command("brew install --cask android-studio", capture_output=True)
                if install_result["success"]:
                    self.log("Android Studio installed successfully via Homebrew")
                else:
                    self.log(f"Homebrew Android Studio installation failed: {install_result['stderr']}")
            else:
                self.log("Homebrew not found, will try direct SDK installation")
            
            # Now install Android SDK command line tools
            self.log("Installing Android SDK command line tools...")
            sdk_result = self.run_command("brew install android-commandlinetools", capture_output=True)
            if sdk_result["success"]:
                self.log("Android SDK command line tools installed successfully")
                # Set up SDK path
                android_home = os.path.expanduser("~/Library/Android/sdk")
                os.makedirs(android_home, exist_ok=True)
                os.environ["ANDROID_HOME"] = android_home
                self.log(f"Set ANDROID_HOME={android_home}")
                
                # Install SDK components
                self._install_android_sdk_components(android_home)
                
                req.installed = True
                req.status = SystemStatus.COMPLETED
                self.log("Android SDK setup completed successfully")
            else:
                self.log("Homebrew SDK installation failed, trying direct download...")
                self._install_android_sdk_direct(os_name)
                
        elif os_name == "windows":
            # Install Android Studio
            winget_result = self.run_command("winget install Google.AndroidStudio", capture_output=True)
            if winget_result["success"]:
                self.log("Android Studio installed successfully via winget")
            else:
                self.log("winget installation failed")
            
            # Install Android SDK
            self._install_android_sdk_direct(os_name)
            
        elif os_name == "linux":
            # For Linux, install SDK directly
            self._install_android_sdk_direct(os_name)
        
        return req
    
    def _install_android_sdk_direct(self, os_name: str):
        """Install Android SDK directly by downloading and setting up"""
        self.log("Installing Android SDK directly...")
        
        if os_name == "mac":
            android_home = os.path.expanduser("~/Library/Android/sdk")
            os.makedirs(android_home, exist_ok=True)
            
            # Download command line tools
            cmdline_url = "https://dl.google.com/android/repository/commandlinetools-mac-9477386_latest.zip"
            cmdline_zip = os.path.join(android_home, "cmdline-tools.zip")
            
            self.log("Downloading Android SDK command line tools...")
            download_result = self.run_command(f"curl -L -o '{cmdline_zip}' '{cmdline_url}'", capture_output=True)
            
            if download_result["success"]:
                # Extract and setup
                extract_result = self.run_command(f"cd '{android_home}' && unzip -q cmdline-tools.zip", capture_output=True)
                if extract_result["success"]:
                    # Move to proper location
                    move_result = self.run_command(f"cd '{android_home}' && mkdir -p cmdline-tools/latest && mv cmdline-tools/* cmdline-tools/latest/", capture_output=True)
                    if move_result["success"]:
                        os.environ["ANDROID_HOME"] = android_home
                        self.log(f"Set ANDROID_HOME={android_home}")
                        self._install_android_sdk_components(android_home)
                    else:
                        self.log("Failed to setup command line tools")
                else:
                    self.log("Failed to extract command line tools")
            else:
                self.log("Failed to download command line tools")
                
        elif os_name == "windows":
            android_home = os.path.expanduser("~/AppData/Local/Android/Sdk")
            os.makedirs(android_home, exist_ok=True)
            # Windows implementation would go here
            
        elif os_name == "linux":
            android_home = os.path.expanduser("~/Android/Sdk")
            os.makedirs(android_home, exist_ok=True)
            # Linux implementation would go here
    
    def _install_android_sdk_components(self, android_home: str):
        """Install essential Android SDK components"""
        self.log("Installing Android SDK components...")
        
        # Add sdkmanager to PATH
        sdkmanager_path = os.path.join(android_home, "cmdline-tools", "latest", "bin")
        current_path = os.environ.get("PATH", "")
        if sdkmanager_path not in current_path:
            os.environ["PATH"] = current_path + ":" + sdkmanager_path
        
        # Accept licenses
        self.log("Accepting Android SDK licenses...")
        license_result = self.run_command(f"yes | {sdkmanager_path}/sdkmanager --licenses", capture_output=True)
        
        # Install essential components
        components = [
            "platform-tools",
            "platforms;android-33",
            "platforms;android-32", 
            "build-tools;33.0.0",
            "build-tools;32.0.0"
        ]
        
        for component in components:
            self.log(f"Installing {component}...")
            install_result = self.run_command(f"{sdkmanager_path}/sdkmanager '{component}'", capture_output=True)
            if install_result["success"]:
                self.log(f"✅ {component} installed successfully")
            else:
                self.log(f"⚠️ Failed to install {component}: {install_result.get('stderr', 'Unknown error')}")
        
        self.log("Android SDK components installation completed")
    
    def install_xcode(self, req: RequirementStatus, os_name: str) -> RequirementStatus:
        """Install Xcode (macOS only)"""
        if os_name != "mac":
            return req
            
        # Check if Xcode is already installed first
        check_result = self.run_command("xcodebuild -version", capture_output=True)
        if check_result["success"]:
            req.installed = True
            req.status = SystemStatus.COMPLETED
            req.version = check_result["stdout"].strip()
            self.log("✓ Xcode is already installed and working")
            return req
        
        # Only show installation instructions if not installed
        self.log("Installing Xcode...")
        self.log("Xcode must be installed from the Mac App Store")
        self.log("Please install Xcode from: https://apps.apple.com/app/xcode/id497799835")
        self.log("After installation, open Xcode and accept the license agreement")
        self.log("Xcode installation requires manual download from App Store")
        
        return req
    
    def install_cocoapods(self, req: RequirementStatus, os_name: str) -> RequirementStatus:
        """Install CocoaPods"""
        if os_name != "mac":
            return req
            
        self.log("Installing CocoaPods...")
        
        # Check if already installed
        check_result = self.run_command("pod --version", capture_output=True)
        if check_result["success"]:
            req.installed = True
            req.status = SystemStatus.COMPLETED
            self.log("CocoaPods already installed")
            return req
        
        # Try installing via Homebrew first (better Ruby management)
        brew_result = self.run_command("which brew", capture_output=True)
        if brew_result["success"]:
            self.log("Installing CocoaPods via Homebrew...")
            install_result = self.run_command("brew install cocoapods", capture_output=True)
            if install_result["success"]:
                req.installed = True
                req.status = SystemStatus.COMPLETED
                self.log("CocoaPods installed successfully via Homebrew")
                return req
            else:
                self.log(f"Homebrew CocoaPods installation failed: {install_result['stderr']}")
        
        # Fallback to gem installation
        self.log("Trying gem installation...")
        install_result = self.run_command("sudo gem install cocoapods", capture_output=True)
        if install_result["success"]:
            req.installed = True
            req.status = SystemStatus.COMPLETED
            self.log("CocoaPods installed successfully via gem")
        else:
            self.log(f"CocoaPods installation failed: {install_result['stderr']}")
            self.log("Please install CocoaPods manually:")
            self.log("1. Update Ruby: brew install ruby")
            self.log("2. Install CocoaPods: sudo gem install cocoapods")
        
        return req
    
    def install_xcode_tools(self, req: RequirementStatus, os_name: str) -> RequirementStatus:
        """Install Xcode Command Line Tools (macOS only)"""
        if os_name != "mac":
            return req
            
        self.log("Installing Xcode Command Line Tools...")
        
        install_result = self.run_command("xcode-select --install", capture_output=True)
        if install_result["success"]:
            req.installed = True
            req.status = SystemStatus.COMPLETED
            self.log("Xcode Command Line Tools installation initiated")
            self.log("Please complete the installation in the popup window")
        else:
            # Check if already installed
            check_result = self.run_command("xcode-select --version", capture_output=True)
            if check_result["success"]:
                req.installed = True
                req.status = SystemStatus.COMPLETED
                self.log("Xcode Command Line Tools already installed")
            else:
                self.log(f"Xcode Command Line Tools installation failed: {install_result['stderr']}")
        
        return req
    
    def install_expo_cli(self, req: RequirementStatus, os_name: str) -> RequirementStatus:
        """Install Expo CLI"""
        self.log("Installing Expo CLI...")
        
        install_result = self.run_command("npm install -g @expo/cli", capture_output=True)
        if install_result["success"]:
            req.installed = True
            req.status = SystemStatus.COMPLETED
            self.log("Expo CLI installed successfully")
        else:
            self.log(f"Expo CLI installation failed: {install_result['stderr']}")
        
        return req
    
    def configure_environment_variables(self, os_name: str) -> Dict[str, Any]:
        """Configure essential environment variables for React Native development"""
        self.log("Configuring environment variables...")
        
        config_result = {
            "success": True,
            "configured_vars": [],
            "warnings": [],
            "instructions": []
        }
        
        # Configure ANDROID_HOME
        android_home = self._find_android_sdk_path(os_name)
        if android_home:
            config_result["configured_vars"].append(f"ANDROID_HOME={android_home}")
            self._set_environment_variable("ANDROID_HOME", android_home)
        
        # Configure JAVA_HOME
        java_home = self._find_java_home_path(os_name)
        if java_home:
            config_result["configured_vars"].append(f"JAVA_HOME={java_home}")
            self._set_environment_variable("JAVA_HOME", java_home)
        
        # Configure PATH
        self._configure_path_variables(os_name, config_result)
        
        return config_result
    
    def _find_android_sdk_path(self, os_name: str) -> str:
        """Find Android SDK installation path"""
        common_paths = []
        
        if os_name == "mac":
            common_paths = [
                os.path.expanduser("~/Library/Android/sdk"),
                "/Users/{}/Library/Android/sdk".format(os.getenv("USER", "user")),
                "/Users/heena/Library/Android/sdk",
                "/Users/heena/Android/Sdk",
                "/usr/local/android-sdk",
                "/opt/android-sdk",
                os.path.expanduser("~/Android/Sdk"),
                "/Applications/Android Studio.app/Contents/sdk"
            ]
        elif os_name == "windows":
            common_paths = [
                os.path.expanduser("~/AppData/Local/Android/Sdk"),
                "C:\\Android\\Sdk",
                "C:\\Users\\{}\\AppData\\Local\\Android\\Sdk".format(os.getenv("USERNAME", "user"))
            ]
        elif os_name == "linux":
            common_paths = [
                os.path.expanduser("~/Android/Sdk"),
                "/usr/local/android-sdk",
                "/opt/android-sdk"
            ]
        
        for path in common_paths:
            if os.path.exists(path):
                # Check if it has platform-tools (indicates it's a valid SDK)
                if os.path.exists(os.path.join(path, "platform-tools")):
                    self.log(f"Found Android SDK at: {path}")
                    return path
                else:
                    self.log(f"Found Android directory at: {path} but missing platform-tools")
        
        self.log("Android SDK path not found automatically")
        return None
    
    def _find_java_home_path(self, os_name: str) -> str:
        """Find Java installation path"""
        # Try to find Java using system commands
        java_path_result = self.run_command("java -XshowSettings:properties -version 2>&1 | grep java.home", capture_output=True)
        if java_path_result["success"]:
            java_home = java_path_result["stdout"].strip().split("=")[-1].strip()
            if os.path.exists(java_home):
                self.log(f"Found Java at: {java_home}")
                return java_home
        
        # Try using java_home command on macOS
        if os_name == "mac":
            java_home_result = self.run_command("/usr/libexec/java_home", capture_output=True)
            if java_home_result["success"]:
                java_home = java_home_result["stdout"].strip()
                if os.path.exists(java_home):
                    self.log(f"Found Java via java_home: {java_home}")
                    return java_home
        
        # Fallback to common paths
        common_paths = []
        if os_name == "mac":
            common_paths = [
                "/opt/homebrew/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home",
                "/opt/homebrew/opt/openjdk@11/libexec/openjdk.jdk/Contents/Home",
                "/Library/Java/JavaVirtualMachines/openjdk-17.jdk/Contents/Home",
                "/usr/lib/jvm/java-17-openjdk",
                "/Library/Java/Home",
                "/System/Library/Frameworks/JavaVM.framework/Home"
            ]
        elif os_name == "windows":
            common_paths = [
                "C:\\Program Files\\Eclipse Adoptium\\jdk-17.0.0.0-hotspot",
                "C:\\Program Files\\Java\\jdk-17"
            ]
        elif os_name == "linux":
            common_paths = [
                "/usr/lib/jvm/java-17-openjdk",
                "/usr/lib/jvm/java-17-openjdk-amd64"
            ]
        
        for path in common_paths:
            if os.path.exists(path):
                self.log(f"Found Java at: {path}")
                return path
        
        self.log("Java path not found automatically")
        return None
    
    def _set_environment_variable(self, var_name: str, var_value: str):
        """Set environment variable for current session and export to shell"""
        os.environ[var_name] = var_value
        self.log(f"Set {var_name}={var_value}")
        
        # Export to shell profile files for permanent setup
        try:
            import subprocess
            
            # Add to .bash_profile and .zshrc
            export_line = f"export {var_name}='{var_value}'"
            
            # Add to .bash_profile
            subprocess.run(f"echo '{export_line}' >> ~/.bash_profile", shell=True, check=False)
            
            # Add to .zshrc
            subprocess.run(f"echo '{export_line}' >> ~/.zshrc", shell=True, check=False)
            
            # Also try to export for current session
            subprocess.run(f"export {var_name}='{var_value}'", shell=True, check=False)
            
            self.log(f"Exported {var_name} to shell profile files")
        except Exception as e:
            self.log(f"Failed to export {var_name}: {str(e)}")
    
    def _configure_path_variables(self, os_name: str, config_result: Dict[str, Any]):
        """Configure PATH variables for React Native development"""
        path_additions = []
        
        # Add Android SDK tools to PATH
        android_home = os.environ.get("ANDROID_HOME")
        if android_home:
            android_tools = [
                os.path.join(android_home, "platform-tools"),
                os.path.join(android_home, "tools"),
                os.path.join(android_home, "tools", "bin")
            ]
            for tool_path in android_tools:
                if os.path.exists(tool_path):
                    path_additions.append(tool_path)
        
        # Add Java to PATH
        java_home = os.environ.get("JAVA_HOME")
        if java_home:
            java_bin = os.path.join(java_home, "bin")
            if os.path.exists(java_bin):
                path_additions.append(java_bin)
        
        # Update PATH
        if path_additions:
            current_path = os.environ.get("PATH", "")
            new_path = current_path + os.pathsep + os.pathsep.join(path_additions)
            os.environ["PATH"] = new_path
            
            # Export PATH to shell profile files
            try:
                import subprocess
                path_export = f"export PATH=\"$PATH{os.pathsep}{os.pathsep.join(path_additions)}\""
                subprocess.run(f"echo '{path_export}' >> ~/.bash_profile", shell=True, check=False)
                subprocess.run(f"echo '{path_export}' >> ~/.zshrc", shell=True, check=False)
                self.log(f"Exported PATH updates to shell profile files")
            except Exception as e:
                self.log(f"Failed to export PATH: {str(e)}")
            
            config_result["configured_vars"].append(f"PATH updated with: {', '.join(path_additions)}")
            self.log(f"Updated PATH with: {', '.join(path_additions)}")
    
    def generate_environment_setup_instructions(self, os_name: str) -> List[str]:
        """Generate instructions for permanent environment variable setup"""
        instructions = []
        
        if os_name == "mac":
            instructions.extend([
                "Add the following to your ~/.zshrc or ~/.bash_profile:",
                "export ANDROID_HOME=$HOME/Library/Android/sdk",
                "export JAVA_HOME=$(/usr/libexec/java_home -v 17)",
                "export PATH=$PATH:$ANDROID_HOME/platform-tools",
                "export PATH=$PATH:$ANDROID_HOME/tools",
                "export PATH=$PATH:$JAVA_HOME/bin",
                "",
                "Then run: source ~/.zshrc (or ~/.bash_profile)"
            ])
        elif os_name == "windows":
            instructions.extend([
                "Add these environment variables in System Properties:",
                "ANDROID_HOME = %USERPROFILE%\\AppData\\Local\\Android\\Sdk",
                "JAVA_HOME = C:\\Program Files\\Eclipse Adoptium\\jdk-17.0.0.0-hotspot",
                "",
                "Add these to your PATH:",
                "%ANDROID_HOME%\\platform-tools",
                "%ANDROID_HOME%\\tools",
                "%JAVA_HOME%\\bin"
            ])
        elif os_name == "linux":
            instructions.extend([
                "Add the following to your ~/.bashrc or ~/.profile:",
                "export ANDROID_HOME=$HOME/Android/Sdk",
                "export JAVA_HOME=/usr/lib/jvm/java-17-openjdk",
                "export PATH=$PATH:$ANDROID_HOME/platform-tools",
                "export PATH=$PATH:$ANDROID_HOME/tools",
                "export PATH=$PATH:$JAVA_HOME/bin",
                "",
                "Then run: source ~/.bashrc"
            ])
        
        return instructions
    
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
