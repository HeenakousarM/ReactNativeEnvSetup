"""
Recovery Manager for React Native Environment Setup
"""
import os
import time
import subprocess
from typing import Dict, Any, List, Optional, Callable
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from models import SetupRequest, SetupResult, SystemStatus
from error_handler import ErrorHandler, SetupError, ErrorType, ErrorSeverity

class RecoveryManager:
    """Manages recovery operations for failed setup processes"""
    
    def __init__(self):
        self.console = Console()
        self.error_handler = ErrorHandler()
        self.recovery_strategies = {
            "dependency_missing": self._recover_missing_dependency,
            "permission_denied": self._recover_permission_issue,
            "network_error": self._recover_network_issue,
            "configuration_error": self._recover_configuration_issue,
            "system_incompatible": self._recover_system_issue
        }
    
    def attempt_recovery(self, error: Exception, context: Dict[str, Any]) -> Dict[str, Any]:
        """Attempt to recover from a setup error"""
        try:
            # Handle error through error handler
            error_result = self.error_handler.handle_error(error, context)
            
            if not error_result["should_continue"]:
                return error_result
            
            # Attempt specific recovery based on error type
            recovery_result = self._execute_recovery_strategy(error_result["error_info"], context)
            
            return {
                "success": recovery_result["success"],
                "should_continue": recovery_result["should_continue"],
                "message": recovery_result["message"],
                "recovery_actions": recovery_result.get("actions", [])
            }
            
        except Exception as recovery_error:
            self.console.print(f"[red]Recovery failed: {str(recovery_error)}[/red]")
            return {
                "success": False,
                "should_continue": False,
                "message": f"Recovery failed: {str(recovery_error)}"
            }
    
    def _execute_recovery_strategy(self, error_info: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute appropriate recovery strategy based on error type"""
        error_type = error_info["type"]
        error_message = error_info["message"].lower()
        
        # Determine recovery strategy
        if "not found" in error_message or "missing" in error_message:
            strategy = "dependency_missing"
        elif "permission" in error_message or "access denied" in error_message:
            strategy = "permission_denied"
        elif "network" in error_message or "connection" in error_message:
            strategy = "network_error"
        elif "config" in error_message or "setting" in error_message:
            strategy = "configuration_error"
        elif "system" in error_message or "os" in error_message:
            strategy = "system_incompatible"
        else:
            strategy = "dependency_missing"  # Default fallback
        
        # Execute recovery strategy
        if strategy in self.recovery_strategies:
            return self.recovery_strategies[strategy](error_info, context)
        else:
            return {
                "success": False,
                "should_continue": False,
                "message": "No recovery strategy available"
            }
    
    def _recover_missing_dependency(self, error_info: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Recover from missing dependency errors"""
        error_message = error_info["message"].lower()
        actions = []
        
        # Node.js recovery
        if "node" in error_message:
            actions.extend(self._install_nodejs())
        
        # npm recovery
        elif "npm" in error_message:
            actions.extend(self._install_npm())
        
        # Java recovery
        elif "java" in error_message:
            actions.extend(self._install_java())
        
        # Android SDK recovery
        elif "android" in error_message:
            actions.extend(self._install_android_sdk())
        
        # Xcode recovery (macOS)
        elif "xcode" in error_message:
            actions.extend(self._install_xcode())
        
        # Generic dependency recovery
        else:
            actions.extend(self._install_generic_dependency(error_message))
        
        return {
            "success": len(actions) > 0,
            "should_continue": True,
            "message": f"Attempted to install missing dependency",
            "actions": actions
        }
    
    def _recover_permission_issue(self, error_info: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Recover from permission issues"""
        actions = []
        
        # Check if running as administrator
        if os.name == "nt":  # Windows
            actions.append("Run as Administrator")
        else:  # Unix-like
            actions.append("Use sudo for system-wide installations")
        
        # Check file permissions
        actions.extend([
            "Check file permissions",
            "Verify user has write access to target directory",
            "Run with elevated privileges if needed"
        ])
        
        return {
            "success": False,  # Permission issues usually require manual intervention
            "should_continue": False,
            "message": "Permission issue requires manual intervention",
            "actions": actions
        }
    
    def _recover_network_issue(self, error_info: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Recover from network issues"""
        actions = []
        
        # Check internet connection
        actions.append("Verify internet connection")
        
        # Try alternative package managers
        actions.extend([
            "Try using different package manager",
            "Check proxy settings",
            "Use offline installation if available"
        ])
        
        # Retry with different settings
        actions.extend([
            "Retry with increased timeout",
            "Use different registry/mirror",
            "Clear npm cache and retry"
        ])
        
        return {
            "success": False,  # Network issues usually require manual intervention
            "should_continue": True,
            "message": "Network issue recovery attempted",
            "actions": actions
        }
    
    def _recover_configuration_issue(self, error_info: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Recover from configuration issues"""
        actions = []
        
        # Environment variables
        actions.extend([
            "Check environment variables",
            "Set required environment variables",
            "Verify configuration files"
        ])
        
        # Path issues
        actions.extend([
            "Add required paths to PATH",
            "Check if executables are in PATH",
            "Verify installation paths"
        ])
        
        # Configuration files
        actions.extend([
            "Reset configuration to defaults",
            "Check configuration file syntax",
            "Use alternative configuration"
        ])
        
        return {
            "success": False,  # Configuration issues usually require manual intervention
            "should_continue": True,
            "message": "Configuration issue recovery attempted",
            "actions": actions
        }
    
    def _recover_system_issue(self, error_info: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Recover from system compatibility issues"""
        actions = []
        
        # System requirements
        actions.extend([
            "Check system requirements",
            "Update operating system",
            "Install required system components"
        ])
        
        # Architecture issues
        actions.extend([
            "Verify system architecture compatibility",
            "Use compatible versions",
            "Install required system libraries"
        ])
        
        return {
            "success": False,  # System issues usually require manual intervention
            "should_continue": False,
            "message": "System compatibility issue requires manual intervention",
            "actions": actions
        }
    
    def _install_nodejs(self) -> List[str]:
        """Install Node.js"""
        actions = []
        
        # Check OS and provide appropriate installation method
        import platform
        system = platform.system().lower()
        
        if system == "windows":
            actions.extend([
                "Download Node.js from https://nodejs.org",
                "Use winget: winget install OpenJS.NodeJS",
                "Use chocolatey: choco install nodejs"
            ])
        elif system == "darwin":
            actions.extend([
                "Use Homebrew: brew install node",
                "Download from https://nodejs.org",
                "Use nvm: curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash"
            ])
        else:  # Linux
            actions.extend([
                "Use package manager: sudo apt-get install nodejs",
                "Use NodeSource: curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -",
                "Use nvm: curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash"
            ])
        
        return actions
    
    def _install_npm(self) -> List[str]:
        """Install npm"""
        return [
            "npm is usually installed with Node.js",
            "If missing, try: npm install -g npm@latest",
            "Check if Node.js is properly installed"
        ]
    
    def _install_java(self) -> List[str]:
        """Install Java"""
        actions = []
        
        import platform
        system = platform.system().lower()
        
        if system == "windows":
            actions.extend([
                "Download from https://adoptium.net",
                "Use winget: winget install EclipseAdoptium.Temurin.17.JDK",
                "Use chocolatey: choco install openjdk17"
            ])
        elif system == "darwin":
            actions.extend([
                "Use Homebrew: brew install openjdk@17",
                "Download from https://adoptium.net"
            ])
        else:  # Linux
            actions.extend([
                "Use package manager: sudo apt-get install openjdk-17-jdk",
                "Use SDKMAN: curl -s https://get.sdkman.io | bash && sdk install java 17.0.7-tem"
            ])
        
        return actions
    
    def _install_android_sdk(self) -> List[str]:
        """Install Android SDK"""
        return [
            "Download Android Studio from https://developer.android.com/studio",
            "Install Android Studio and follow setup wizard",
            "Set ANDROID_HOME environment variable",
            "Add Android SDK tools to PATH"
        ]
    
    def _install_xcode(self) -> List[str]:
        """Install Xcode (macOS only)"""
        return [
            "Install Xcode from App Store",
            "Install Xcode Command Line Tools: xcode-select --install",
            "Accept Xcode license: sudo xcodebuild -license accept"
        ]
    
    def _install_generic_dependency(self, error_message: str) -> List[str]:
        """Install generic dependency"""
        return [
            "Check if the dependency is available in package manager",
            "Try installing from official source",
            "Check if alternative package is available",
            "Verify system requirements"
        ]
    
    def get_recovery_suggestions(self, error_type: str) -> List[str]:
        """Get recovery suggestions for specific error types"""
        suggestions = {
            "dependency_missing": [
                "Install missing dependency using package manager",
                "Check if dependency is available in alternative repositories",
                "Use offline installation if available"
            ],
            "permission_denied": [
                "Run with administrator/sudo privileges",
                "Check file permissions",
                "Verify user has necessary access rights"
            ],
            "network_error": [
                "Check internet connection",
                "Configure proxy settings if needed",
                "Try different network or registry"
            ],
            "configuration_error": [
                "Check environment variables",
                "Verify configuration files",
                "Reset to default configuration"
            ],
            "system_incompatible": [
                "Check system requirements",
                "Update operating system",
                "Install required system components"
            ]
        }
        
        return suggestions.get(error_type, ["Manual intervention required"])
    
    def display_recovery_summary(self):
        """Display recovery summary"""
        error_summary = self.error_handler.get_error_summary()
        
        if error_summary["total_errors"] == 0:
            self.console.print("[green]✓ No errors encountered[/green]")
            return
        
        # Display error summary
        self.error_handler.display_error_summary()
        
        # Display recovery suggestions
        self.console.print("\n[bold blue]Recovery Suggestions:[/bold blue]")
        for error_type, count in error_summary["errors_by_type"].items():
            suggestions = self.get_recovery_suggestions(error_type)
            self.console.print(f"\n[bold]{error_type.title()} ({count} errors):[/bold]")
            for suggestion in suggestions:
                self.console.print(f"• {suggestion}")
