"""
Test suite for React Native Environment Setup Multi-Agent System
"""
import pytest
import unittest
from unittest.mock import Mock, patch, MagicMock
import os
import sys
import tempfile
import shutil

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import SetupRequest, OperatingSystem, SetupMethod, SystemStatus
from agents.os_detection_agent import OSDetectionAgent
from agents.environment_validation_agent import EnvironmentValidationAgent
from agents.rn_cli_setup_agent import RNCLISetupAgent
from agents.expo_setup_agent import ExpoSetupAgent
from error_handler import ErrorHandler, SetupError, ErrorType, ErrorSeverity
from recovery_manager import RecoveryManager

class TestOSDetectionAgent(unittest.TestCase):
    """Test cases for OS Detection Agent"""
    
    def setUp(self):
        self.agent = OSDetectionAgent()
    
    def test_agent_initialization(self):
        """Test agent initialization"""
        self.assertEqual(self.agent.name, "OS Detection Agent")
        self.assertEqual(self.agent.description, "Detects and validates the operating system for React Native setup")
    
    def test_get_system_info(self):
        """Test system information retrieval"""
        system_info = self.agent.get_system_info()
        
        self.assertIsNotNone(system_info.operating_system)
        self.assertIsNotNone(system_info.architecture)
        self.assertIsNotNone(system_info.platform)
        self.assertIsNotNone(system_info.python_version)
        self.assertIsNotNone(system_info.detected_os)
    
    def test_detect_os(self):
        """Test OS detection"""
        os_name = self.agent.detect_os()
        self.assertIn(os_name, ["windows", "mac", "linux", "unknown"])
    
    @patch('agents.os_detection_agent.OSDetectionAgent.run_command')
    def test_validate_os_support(self, mock_run_command):
        """Test OS support validation"""
        # Mock system info
        system_info = Mock()
        system_info.operating_system = "mac"
        system_info.architecture = "x86_64"
        system_info.platform = "macOS-10.15.7-x86_64-i386-64bit"
        
        # Mock command results
        mock_run_command.return_value = {
            "success": True,
            "stdout": "Xcode Command Line Tools 12.4",
            "stderr": "",
            "returncode": 0
        }
        
        result = self.agent.validate_os_support(system_info)
        
        self.assertIsInstance(result, dict)
        self.assertIn("is_supported", result)
        self.assertIn("os", result)
        self.assertIn("architecture", result)
        self.assertIn("platform", result)
    
    def test_get_platform_specific_info(self):
        """Test platform-specific information retrieval"""
        # Test Windows
        windows_info = self.agent.get_platform_specific_info("windows")
        self.assertIn("requirements", windows_info)
        self.assertIn("installation_commands", windows_info)
        self.assertIn("troubleshooting", windows_info)
        
        # Test macOS
        mac_info = self.agent.get_platform_specific_info("mac")
        self.assertIn("requirements", mac_info)
        self.assertIn("installation_commands", mac_info)
        self.assertIn("troubleshooting", mac_info)
        
        # Test Linux
        linux_info = self.agent.get_platform_specific_info("linux")
        self.assertIn("requirements", linux_info)
        self.assertIn("installation_commands", linux_info)
        self.assertIn("troubleshooting", linux_info)

class TestEnvironmentValidationAgent(unittest.TestCase):
    """Test cases for Environment Validation Agent"""
    
    def setUp(self):
        self.agent = EnvironmentValidationAgent()
    
    def test_agent_initialization(self):
        """Test agent initialization"""
        self.assertEqual(self.agent.name, "Environment Validation Agent")
        self.assertEqual(self.agent.description, "Validates and checks all required dependencies for React Native development")
    
    @patch('agents.environment_validation_agent.EnvironmentValidationAgent.run_command')
    def test_validate_cli_requirements(self, mock_run_command):
        """Test CLI requirements validation"""
        # Mock command results
        mock_run_command.return_value = {
            "success": True,
            "stdout": "v18.17.0",
            "stderr": "",
            "returncode": 0
        }
        
        requirements = self.agent.validate_cli_requirements("mac")
        
        self.assertIsInstance(requirements, list)
        self.assertGreater(len(requirements), 0)
        
        # Check that we have Node.js requirement
        node_req = next((req for req in requirements if req.name == "Node.js"), None)
        self.assertIsNotNone(node_req)
    
    @patch('agents.environment_validation_agent.EnvironmentValidationAgent.run_command')
    def test_validate_expo_requirements(self, mock_run_command):
        """Test Expo requirements validation"""
        # Mock command results
        mock_run_command.return_value = {
            "success": True,
            "stdout": "v18.17.0",
            "stderr": "",
            "returncode": 0
        }
        
        requirements = self.agent.validate_expo_requirements("mac")
        
        self.assertIsInstance(requirements, list)
        self.assertGreater(len(requirements), 0)
        
        # Check that we have Node.js requirement
        node_req = next((req for req in requirements if req.name == "Node.js"), None)
        self.assertIsNotNone(node_req)
    
    def test_check_environment_variables(self):
        """Test environment variables checking"""
        env_vars = self.agent.check_environment_variables("mac")
        
        self.assertIsInstance(env_vars, dict)
        self.assertIn("ANDROID_HOME", env_vars)
        self.assertIn("ANDROID_SDK_ROOT", env_vars)
        self.assertIn("JAVA_HOME", env_vars)
        self.assertIn("PATH", env_vars)
        self.assertIn("NODE_PATH", env_vars)
    
    def test_get_overall_status(self):
        """Test overall status calculation"""
        # Test with all requirements met
        requirements = [
            Mock(status=SystemStatus.COMPLETED),
            Mock(status=SystemStatus.COMPLETED),
            Mock(status=SystemStatus.COMPLETED)
        ]
        
        status = self.agent.get_overall_status(requirements)
        self.assertEqual(status, "READY")
        
        # Test with some requirements failed
        requirements = [
            Mock(status=SystemStatus.COMPLETED),
            Mock(status=SystemStatus.FAILED),
            Mock(status=SystemStatus.COMPLETED)
        ]
        
        status = self.agent.get_overall_status(requirements)
        self.assertEqual(status, "PARTIAL")
        
        # Test with all requirements failed
        requirements = [
            Mock(status=SystemStatus.FAILED),
            Mock(status=SystemStatus.FAILED),
            Mock(status=SystemStatus.FAILED)
        ]
        
        status = self.agent.get_overall_status(requirements)
        self.assertEqual(status, "NOT_READY")

class TestRNCLISetupAgent(unittest.TestCase):
    """Test cases for React Native CLI Setup Agent"""
    
    def setUp(self):
        self.agent = RNCLISetupAgent()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_agent_initialization(self):
        """Test agent initialization"""
        self.assertEqual(self.agent.name, "React Native CLI Setup Agent")
        self.assertEqual(self.agent.description, "Sets up React Native CLI development environment")
    
    @patch('agents.rn_cli_setup_agent.RNCLISetupAgent.run_command')
    def test_install_react_native_cli(self, mock_run_command):
        """Test React Native CLI installation"""
        # Mock command results
        mock_run_command.return_value = {
            "success": True,
            "stdout": "React Native CLI 0.72.0",
            "stderr": "",
            "returncode": 0
        }
        
        result = self.agent.install_react_native_cli()
        
        self.assertIsInstance(result, dict)
        self.assertIn("uninstall_result", result)
        self.assertIn("install_result", result)
        self.assertIn("verify_result", result)
        self.assertIn("success", result)
    
    @patch('agents.rn_cli_setup_agent.RNCLISetupAgent.run_command')
    def test_create_react_native_project(self, mock_run_command):
        """Test React Native project creation"""
        # Mock command results
        mock_run_command.return_value = {
            "success": True,
            "stdout": "Project created successfully",
            "stderr": "",
            "returncode": 0
        }
        
        setup_request = {
            "project_name": "TestProject",
            "target_directory": self.temp_dir
        }
        
        result = self.agent.create_react_native_project(setup_request)
        
        self.assertIsInstance(result, dict)
        self.assertIn("success", result)
        self.assertIn("project_path", result)
        self.assertIn("project_name", result)
    
    def test_get_next_steps(self):
        """Test next steps generation"""
        next_steps = self.agent.get_next_steps()
        
        self.assertIsInstance(next_steps, list)
        self.assertGreater(len(next_steps), 0)
        
        # Check for specific steps
        steps_text = " ".join(next_steps)
        self.assertIn("react-native doctor", steps_text)
        self.assertIn("run-android", steps_text)
        self.assertIn("run-ios", steps_text)

class TestExpoSetupAgent(unittest.TestCase):
    """Test cases for Expo Setup Agent"""
    
    def setUp(self):
        self.agent = ExpoSetupAgent()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_agent_initialization(self):
        """Test agent initialization"""
        self.assertEqual(self.agent.name, "Expo Setup Agent")
        self.assertEqual(self.agent.description, "Sets up Expo development environment for React Native")
    
    @patch('agents.expo_setup_agent.ExpoSetupAgent.run_command')
    def test_install_expo_cli(self, mock_run_command):
        """Test Expo CLI installation"""
        # Mock command results
        mock_run_command.return_value = {
            "success": True,
            "stdout": "Expo CLI 0.4.0",
            "stderr": "",
            "returncode": 0
        }
        
        result = self.agent.install_expo_cli()
        
        self.assertIsInstance(result, dict)
        self.assertIn("install_result", result)
        self.assertIn("verify_result", result)
        self.assertIn("help_result", result)
        self.assertIn("success", result)
    
    @patch('agents.expo_setup_agent.ExpoSetupAgent.run_command')
    def test_create_expo_project(self, mock_run_command):
        """Test Expo project creation"""
        # Mock command results
        mock_run_command.return_value = {
            "success": True,
            "stdout": "Project created successfully",
            "stderr": "",
            "returncode": 0
        }
        
        setup_request = {
            "project_name": "TestExpoProject",
            "target_directory": self.temp_dir
        }
        
        result = self.agent.create_expo_project(setup_request)
        
        self.assertIsInstance(result, dict)
        self.assertIn("success", result)
        self.assertIn("project_path", result)
        self.assertIn("project_name", result)
    
    def test_get_next_steps(self):
        """Test next steps generation"""
        next_steps = self.agent.get_next_steps()
        
        self.assertIsInstance(next_steps, list)
        self.assertGreater(len(next_steps), 0)
        
        # Check for specific steps
        steps_text = " ".join(next_steps)
        self.assertIn("expo start", steps_text)
        self.assertIn("Expo Go", steps_text)
        self.assertIn("QR code", steps_text)

class TestErrorHandler(unittest.TestCase):
    """Test cases for Error Handler"""
    
    def setUp(self):
        self.error_handler = ErrorHandler()
    
    def test_error_handler_initialization(self):
        """Test error handler initialization"""
        self.assertIsNotNone(self.error_handler.console)
        self.assertEqual(len(self.error_handler.error_history), 0)
        self.assertEqual(len(self.error_handler.recovery_attempts), 0)
    
    def test_categorize_error(self):
        """Test error categorization"""
        # Test network error
        network_error = Exception("Network connection timeout")
        error_info = self.error_handler._categorize_error(network_error)
        
        self.assertEqual(error_info["type"], ErrorType.NETWORK)
        self.assertEqual(error_info["severity"], ErrorSeverity.MEDIUM)
        self.assertEqual(error_info["recovery_strategy"], ErrorRecoveryStrategy.RETRY)
        
        # Test permission error
        permission_error = Exception("Permission denied")
        error_info = self.error_handler._categorize_error(permission_error)
        
        self.assertEqual(error_info["type"], ErrorType.PERMISSION)
        self.assertEqual(error_info["severity"], ErrorSeverity.HIGH)
        self.assertEqual(error_info["recovery_strategy"], ErrorRecoveryStrategy.MANUAL)
    
    def test_handle_error(self):
        """Test error handling"""
        error = Exception("Test error")
        context = {"test": "context"}
        
        result = self.error_handler.handle_error(error, context)
        
        self.assertIsInstance(result, dict)
        self.assertIn("error_info", result)
        self.assertIn("recovery_result", result)
        self.assertIn("should_continue", result)
    
    def test_get_error_summary(self):
        """Test error summary generation"""
        # Add some test errors
        self.error_handler.error_history = [
            {"type": ErrorType.NETWORK, "severity": ErrorSeverity.MEDIUM},
            {"type": ErrorType.PERMISSION, "severity": ErrorSeverity.HIGH},
            {"type": ErrorType.NETWORK, "severity": ErrorSeverity.MEDIUM}
        ]
        
        summary = self.error_handler.get_error_summary()
        
        self.assertEqual(summary["total_errors"], 3)
        self.assertEqual(summary["errors_by_type"]["network"], 2)
        self.assertEqual(summary["errors_by_type"]["permission"], 1)
        self.assertEqual(summary["errors_by_severity"]["medium"], 2)
        self.assertEqual(summary["errors_by_severity"]["high"], 1)

class TestRecoveryManager(unittest.TestCase):
    """Test cases for Recovery Manager"""
    
    def setUp(self):
        self.recovery_manager = RecoveryManager()
    
    def test_recovery_manager_initialization(self):
        """Test recovery manager initialization"""
        self.assertIsNotNone(self.recovery_manager.console)
        self.assertIsNotNone(self.recovery_manager.error_handler)
        self.assertIsInstance(self.recovery_manager.recovery_strategies, dict)
    
    def test_attempt_recovery(self):
        """Test recovery attempt"""
        error = Exception("Test error")
        context = {"test": "context"}
        
        result = self.recovery_manager.attempt_recovery(error, context)
        
        self.assertIsInstance(result, dict)
        self.assertIn("success", result)
        self.assertIn("should_continue", result)
        self.assertIn("message", result)
    
    def test_get_recovery_suggestions(self):
        """Test recovery suggestions"""
        suggestions = self.recovery_manager.get_recovery_suggestions("dependency_missing")
        
        self.assertIsInstance(suggestions, list)
        self.assertGreater(len(suggestions), 0)
        
        # Check for specific suggestions
        suggestions_text = " ".join(suggestions)
        self.assertIn("package manager", suggestions_text)
        self.assertIn("install", suggestions_text)

if __name__ == "__main__":
    unittest.main()
