"""
OS Detection and Validation Agent for React Native Environment Setup
"""
import platform
import subprocess
import os
import time
from typing import Dict, Any, List
from .base_agent import BaseAgent
from models import AgentResult, SystemInfo, OperatingSystem, SetupRequest

class OSDetectionAgent(BaseAgent):
    """Agent responsible for detecting and validating the operating system"""
    
    def __init__(self):
        super().__init__(
            name="OS Detection Agent",
            description="Detects and validates the operating system for React Native setup"
        )
    
    def execute(self, context: Dict[str, Any]) -> AgentResult:
        """Execute OS detection and validation"""
        start_time = time.time()
        
        try:
            self.log("Starting OS detection and validation")
            
            # Get system information
            system_info = self.get_system_info()
            
            # Validate OS support
            os_validation = self.validate_os_support(system_info)
            
            # Get platform-specific information
            platform_info = self.get_platform_specific_info(system_info.operating_system)
            
            result = {
                "system_info": system_info.dict(),
                "os_validation": os_validation,
                "platform_info": platform_info,
                "recommendations": self.get_os_recommendations(system_info)
            }
            
            execution_time = time.time() - start_time
            
            return AgentResult(
                agent_name=self.name,
                task_id=context.get("task_id", "os_detection"),
                success=True,
                result=result,
                execution_time=execution_time
            )
            
        except Exception as e:
            self.log(f"OS detection failed: {str(e)}", "ERROR")
            return AgentResult(
                agent_name=self.name,
                task_id=context.get("task_id", "os_detection"),
                success=False,
                result={},
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    def validate_os_support(self, system_info: SystemInfo) -> Dict[str, Any]:
        """Validate if the OS is supported for React Native development"""
        supported_os = ["windows", "mac", "linux"]
        is_supported = system_info.operating_system in supported_os
        
        validation_result = {
            "is_supported": is_supported,
            "os": system_info.operating_system,
            "architecture": system_info.architecture,
            "platform": system_info.platform,
            "warnings": [],
            "errors": []
        }
        
        if not is_supported:
            validation_result["errors"].append(
                f"Unsupported operating system: {system_info.operating_system}"
            )
        
        # Check for specific OS requirements
        if system_info.operating_system == "windows":
            validation_result.update(self._validate_windows())
        elif system_info.operating_system == "mac":
            validation_result.update(self._validate_mac())
        elif system_info.operating_system == "linux":
            validation_result.update(self._validate_linux())
        
        return validation_result
    
    def _validate_windows(self) -> Dict[str, Any]:
        """Validate Windows-specific requirements"""
        result = {"warnings": [], "errors": []}
        
        # Check for WSL
        wsl_result = self.run_command("wsl --version", capture_output=True)
        if wsl_result["success"]:
            result["warnings"].append("WSL detected - consider using WSL2 for better performance")
        
        # Check for PowerShell version
        ps_result = self.run_command("$PSVersionTable.PSVersion", capture_output=True)
        if ps_result["success"]:
            result["info"] = f"PowerShell version: {ps_result['stdout'].strip()}"
        
        return result
    
    def _validate_mac(self) -> Dict[str, Any]:
        """Validate macOS-specific requirements"""
        result = {"warnings": [], "errors": []}
        
        # Check for Xcode Command Line Tools
        xcode_result = self.run_command("xcode-select --version", capture_output=True)
        if not xcode_result["success"]:
            result["errors"].append("Xcode Command Line Tools not installed")
        else:
            result["info"] = f"Xcode Command Line Tools: {xcode_result['stdout'].strip()}"
        
        # Check for Homebrew
        brew_result = self.run_command("brew --version", capture_output=True)
        if not brew_result["success"]:
            result["warnings"].append("Homebrew not installed - recommended for package management")
        else:
            result["info"] = f"Homebrew: {brew_result['stdout'].strip()}"
        
        return result
    
    def _validate_linux(self) -> Dict[str, Any]:
        """Validate Linux-specific requirements"""
        result = {"warnings": [], "errors": []}
        
        # Check for package manager
        package_managers = ["apt", "yum", "dnf", "pacman", "zypper"]
        available_pm = []
        
        for pm in package_managers:
            pm_result = self.run_command(f"which {pm}", capture_output=True)
            if pm_result["success"]:
                available_pm.append(pm)
        
        if not available_pm:
            result["errors"].append("No supported package manager found")
        else:
            result["info"] = f"Available package managers: {', '.join(available_pm)}"
        
        return result
    
    def get_platform_specific_info(self, os_name: str) -> Dict[str, Any]:
        """Get platform-specific information and requirements"""
        info = {
            "os": os_name,
            "requirements": [],
            "installation_commands": [],
            "troubleshooting": []
        }
        
        if os_name == "windows":
            info.update(self._get_windows_info())
        elif os_name == "mac":
            info.update(self._get_mac_info())
        elif os_name == "linux":
            info.update(self._get_linux_info())
        
        return info
    
    def _get_windows_info(self) -> Dict[str, Any]:
        """Get Windows-specific information"""
        return {
            "requirements": [
                "Windows 10/11 (64-bit)",
                "Node.js 18+",
                "Java 11+",
                "Android Studio",
                "Visual Studio Code (recommended)"
            ],
            "installation_commands": [
                "winget install OpenJS.NodeJS",
                "winget install Oracle.JDK.17",
                "winget install Google.AndroidStudio"
            ],
            "troubleshooting": [
                "Enable Developer Mode in Windows Settings",
                "Install Windows Subsystem for Linux (WSL2) for better performance",
                "Set up environment variables for Android SDK"
            ]
        }
    
    def _get_mac_info(self) -> Dict[str, Any]:
        """Get macOS-specific information"""
        return {
            "requirements": [
                "macOS 10.15+ (Catalina or later)",
                "Node.js 18+",
                "Java 11+",
                "Xcode 14+",
                "Android Studio"
            ],
            "installation_commands": [
                "brew install node",
                "brew install openjdk@17",
                "xcode-select --install",
                "brew install --cask android-studio"
            ],
            "troubleshooting": [
                "Install Xcode from App Store",
                "Accept Xcode license: sudo xcodebuild -license accept",
                "Set up Android SDK path in ~/.zshrc or ~/.bash_profile"
            ]
        }
    
    def _get_linux_info(self) -> Dict[str, Any]:
        """Get Linux-specific information"""
        return {
            "requirements": [
                "Ubuntu 18.04+ or equivalent",
                "Node.js 18+",
                "Java 11+",
                "Android Studio",
                "Build tools (build-essential)"
            ],
            "installation_commands": [
                "curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -",
                "sudo apt-get install -y nodejs",
                "sudo apt-get install openjdk-17-jdk",
                "sudo apt-get install build-essential"
            ],
            "troubleshooting": [
                "Set up udev rules for Android devices",
                "Configure environment variables in ~/.bashrc",
                "Install additional build dependencies if needed"
            ]
        }
    
    def get_os_recommendations(self, system_info: SystemInfo) -> List[str]:
        """Get OS-specific recommendations for React Native setup"""
        recommendations = []
        
        if system_info.operating_system == "windows":
            recommendations.extend([
                "Consider using WSL2 for better performance",
                "Install Windows Terminal for better development experience",
                "Enable Windows Subsystem for Linux"
            ])
        elif system_info.operating_system == "mac":
            recommendations.extend([
                "Install Homebrew for package management",
                "Keep Xcode updated to the latest version",
                "Use iTerm2 for better terminal experience"
            ])
        elif system_info.operating_system == "linux":
            recommendations.extend([
                "Use a modern Linux distribution (Ubuntu 20.04+)",
                "Install additional build tools if needed",
                "Configure proper permissions for Android development"
            ])
        
        return recommendations
