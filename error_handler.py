"""
Error Handling and Recovery Mechanisms for React Native Environment Setup
"""
import time
import traceback
from typing import Dict, Any, List, Optional, Callable
from enum import Enum
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from models import AgentResult, SystemStatus, SetupResult

class ErrorSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ErrorType(str, Enum):
    NETWORK = "network"
    PERMISSION = "permission"
    DEPENDENCY = "dependency"
    CONFIGURATION = "configuration"
    SYSTEM = "system"
    UNKNOWN = "unknown"

class ErrorRecoveryStrategy(str, Enum):
    RETRY = "retry"
    SKIP = "skip"
    FALLBACK = "fallback"
    MANUAL = "manual"
    ABORT = "abort"

class SetupError(Exception):
    """Custom exception for setup errors"""
    
    def __init__(self, message: str, error_type: ErrorType, severity: ErrorSeverity, 
                 recovery_strategy: ErrorRecoveryStrategy = ErrorRecoveryStrategy.MANUAL):
        super().__init__(message)
        self.error_type = error_type
        self.severity = severity
        self.recovery_strategy = recovery_strategy
        self.timestamp = time.time()
        self.traceback = traceback.format_exc()

class ErrorHandler:
    """Centralized error handling and recovery system"""
    
    def __init__(self):
        self.console = Console()
        self.error_history = []
        self.recovery_attempts = {}
        self.max_retry_attempts = 3
        self.retry_delay = 2  # seconds
        
    def handle_error(self, error: Exception, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Handle and categorize errors"""
        error_info = self._categorize_error(error, context)
        self.error_history.append(error_info)
        
        # Log error
        self._log_error(error_info)
        
        # Attempt recovery
        recovery_result = self._attempt_recovery(error_info, context)
        
        return {
            "error_info": error_info,
            "recovery_result": recovery_result,
            "should_continue": recovery_result.get("should_continue", False)
        }
    
    def _categorize_error(self, error: Exception, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Categorize error based on type and context"""
        error_message = str(error)
        error_type = ErrorType.UNKNOWN
        severity = ErrorSeverity.MEDIUM
        recovery_strategy = ErrorRecoveryStrategy.MANUAL
        
        # Network errors
        if any(keyword in error_message.lower() for keyword in ["network", "connection", "timeout", "dns"]):
            error_type = ErrorType.NETWORK
            severity = ErrorSeverity.MEDIUM
            recovery_strategy = ErrorRecoveryStrategy.RETRY
        
        # Permission errors
        elif any(keyword in error_message.lower() for keyword in ["permission", "access denied", "unauthorized"]):
            error_type = ErrorType.PERMISSION
            severity = ErrorSeverity.HIGH
            recovery_strategy = ErrorRecoveryStrategy.MANUAL
        
        # Dependency errors
        elif any(keyword in error_message.lower() for keyword in ["not found", "missing", "install", "package"]):
            error_type = ErrorType.DEPENDENCY
            severity = ErrorSeverity.MEDIUM
            recovery_strategy = ErrorRecoveryStrategy.FALLBACK
        
        # Configuration errors
        elif any(keyword in error_message.lower() for keyword in ["config", "setting", "environment", "variable"]):
            error_type = ErrorType.CONFIGURATION
            severity = ErrorSeverity.MEDIUM
            recovery_strategy = ErrorRecoveryStrategy.FALLBACK
        
        # System errors
        elif any(keyword in error_message.lower() for keyword in ["system", "os", "platform", "architecture"]):
            error_type = ErrorType.SYSTEM
            severity = ErrorSeverity.HIGH
            recovery_strategy = ErrorRecoveryStrategy.MANUAL
        
        return {
            "error": error,
            "message": error_message,
            "type": error_type,
            "severity": severity,
            "recovery_strategy": recovery_strategy,
            "timestamp": time.time(),
            "context": context or {},
            "traceback": traceback.format_exc()
        }
    
    def _log_error(self, error_info: Dict[str, Any]):
        """Log error with appropriate formatting"""
        error_type = error_info["type"]
        severity = error_info["severity"]
        message = error_info["message"]
        
        # Color coding based on severity
        if severity == ErrorSeverity.CRITICAL:
            color = "red"
            icon = "❌"
        elif severity == ErrorSeverity.HIGH:
            color = "orange1"
            icon = "⚠️"
        elif severity == ErrorSeverity.MEDIUM:
            color = "yellow"
            icon = "⚠️"
        else:
            color = "blue"
            icon = "ℹ️"
        
        self.console.print(f"[{color}]{icon} {error_type.value.upper()}: {message}[/{color}]")
        
        if error_info["severity"] in [ErrorSeverity.HIGH, ErrorSeverity.CRITICAL]:
            self.console.print(f"[dim]Traceback: {error_info['traceback']}[/dim]")
    
    def _attempt_recovery(self, error_info: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Attempt to recover from error based on strategy"""
        strategy = error_info["recovery_strategy"]
        error_type = error_info["type"]
        
        if strategy == ErrorRecoveryStrategy.RETRY:
            return self._retry_recovery(error_info, context)
        elif strategy == ErrorRecoveryStrategy.SKIP:
            return self._skip_recovery(error_info, context)
        elif strategy == ErrorRecoveryStrategy.FALLBACK:
            return self._fallback_recovery(error_info, context)
        elif strategy == ErrorRecoveryStrategy.MANUAL:
            return self._manual_recovery(error_info, context)
        else:
            return self._abort_recovery(error_info, context)
    
    def _retry_recovery(self, error_info: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Retry the failed operation"""
        error_key = f"{error_info['type']}_{error_info['message']}"
        attempts = self.recovery_attempts.get(error_key, 0)
        
        if attempts >= self.max_retry_attempts:
            return {
                "success": False,
                "should_continue": False,
                "message": "Max retry attempts exceeded",
                "strategy": "retry_failed"
            }
        
        self.recovery_attempts[error_key] = attempts + 1
        
        # Wait before retry
        time.sleep(self.retry_delay * (attempts + 1))
        
        return {
            "success": True,
            "should_continue": True,
            "message": f"Retrying operation (attempt {attempts + 1}/{self.max_retry_attempts})",
            "strategy": "retry"
        }
    
    def _skip_recovery(self, error_info: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Skip the failed operation and continue"""
        return {
            "success": True,
            "should_continue": True,
            "message": "Skipping failed operation",
            "strategy": "skip"
        }
    
    def _fallback_recovery(self, error_info: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Attempt fallback recovery strategy"""
        error_type = error_info["type"]
        
        if error_type == ErrorType.DEPENDENCY:
            return self._handle_dependency_fallback(error_info, context)
        elif error_type == ErrorType.CONFIGURATION:
            return self._handle_configuration_fallback(error_info, context)
        else:
            return self._manual_recovery(error_info, context)
    
    def _handle_dependency_fallback(self, error_info: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Handle dependency-related fallbacks"""
        # Try alternative installation methods
        suggestions = []
        
        if "node" in error_info["message"].lower():
            suggestions.extend([
                "Try installing Node.js from official website",
                "Use a Node version manager (nvm, n)",
                "Check if Node.js is in PATH"
            ])
        elif "java" in error_info["message"].lower():
            suggestions.extend([
                "Install OpenJDK instead of Oracle JDK",
                "Set JAVA_HOME environment variable",
                "Use SDKMAN to manage Java versions"
            ])
        elif "android" in error_info["message"].lower():
            suggestions.extend([
                "Install Android Studio manually",
                "Set ANDROID_HOME environment variable",
                "Install Android SDK command line tools"
            ])
        
        return {
            "success": False,
            "should_continue": True,
            "message": "Dependency fallback suggestions provided",
            "strategy": "fallback",
            "suggestions": suggestions
        }
    
    def _handle_configuration_fallback(self, error_info: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Handle configuration-related fallbacks"""
        suggestions = [
            "Check environment variables",
            "Verify configuration files",
            "Use default configuration",
            "Manual configuration required"
        ]
        
        return {
            "success": False,
            "should_continue": True,
            "message": "Configuration fallback suggestions provided",
            "strategy": "fallback",
            "suggestions": suggestions
        }
    
    def _manual_recovery(self, error_info: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Provide manual recovery instructions"""
        error_type = error_info["type"]
        message = error_info["message"]
        
        instructions = []
        
        if error_type == ErrorType.PERMISSION:
            instructions.extend([
                "Run with administrator/sudo privileges",
                "Check file permissions",
                "Verify user has necessary access rights"
            ])
        elif error_type == ErrorType.SYSTEM:
            instructions.extend([
                "Check system requirements",
                "Update operating system",
                "Install required system components"
            ])
        elif error_type == ErrorType.NETWORK:
            instructions.extend([
                "Check internet connection",
                "Configure proxy settings if needed",
                "Try different network"
            ])
        
        return {
            "success": False,
            "should_continue": False,
            "message": "Manual intervention required",
            "strategy": "manual",
            "instructions": instructions
        }
    
    def _abort_recovery(self, error_info: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Abort the setup process"""
        return {
            "success": False,
            "should_continue": False,
            "message": "Setup aborted due to critical error",
            "strategy": "abort"
        }
    
    def get_error_summary(self) -> Dict[str, Any]:
        """Get summary of all errors encountered"""
        if not self.error_history:
            return {"total_errors": 0, "errors_by_type": {}, "errors_by_severity": {}}
        
        errors_by_type = {}
        errors_by_severity = {}
        
        for error in self.error_history:
            error_type = error["type"].value
            severity = error["severity"].value
            
            errors_by_type[error_type] = errors_by_type.get(error_type, 0) + 1
            errors_by_severity[severity] = errors_by_severity.get(severity, 0) + 1
        
        return {
            "total_errors": len(self.error_history),
            "errors_by_type": errors_by_type,
            "errors_by_severity": errors_by_severity,
            "recovery_attempts": self.recovery_attempts
        }
    
    def display_error_summary(self):
        """Display error summary in a formatted table"""
        summary = self.get_error_summary()
        
        if summary["total_errors"] == 0:
            self.console.print("[green]✓ No errors encountered[/green]")
            return
        
        # Errors by type table
        type_table = Table(title="Errors by Type")
        type_table.add_column("Type", style="cyan")
        type_table.add_column("Count", style="red")
        
        for error_type, count in summary["errors_by_type"].items():
            type_table.add_row(error_type.title(), str(count))
        
        # Errors by severity table
        severity_table = Table(title="Errors by Severity")
        severity_table.add_column("Severity", style="cyan")
        severity_table.add_column("Count", style="red")
        
        for severity, count in summary["errors_by_severity"].items():
            severity_table.add_row(severity.title(), str(count))
        
        self.console.print(type_table)
        self.console.print(severity_table)
        
        # Recovery attempts
        if summary["recovery_attempts"]:
            self.console.print("\n[bold]Recovery Attempts:[/bold]")
            for error_key, attempts in summary["recovery_attempts"].items():
                self.console.print(f"• {error_key}: {attempts} attempts")
