"""
Configuration settings for the React Native Environment Setup Multi-Agent System
"""
import os
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for the multi-agent system"""
    
    # API Keys
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    CREWAI_API_KEY = os.getenv("CREWAI_API_KEY")
    
    # Model Configuration
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-exp")
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))
    MAX_TOKENS = int(os.getenv("MAX_TOKENS", "4096"))
    
    # System Configuration
    SUPPORTED_OS = ["windows", "mac", "linux"]
    SETUP_METHODS = ["cli", "expo"]
    
    # React Native Requirements
    RN_CLI_REQUIREMENTS = {
        "node": ">=18.0.0",
        "npm": ">=8.0.0",
        "java": ">=11.0.0",
        "android_sdk": "latest",
        "xcode": ">=14.0.0"  # macOS only
    }
    
    EXPO_REQUIREMENTS = {
        "node": ">=18.0.0",
        "npm": ">=8.0.0",
        "expo_cli": "latest"
    }
    
    # Platform-specific commands
    PLATFORM_COMMANDS = {
        "windows": {
            "node_check": "node --version",
            "npm_check": "npm --version",
            "java_check": "java -version",
            "install_node": "winget install OpenJS.NodeJS",
            "install_java": "winget install Oracle.JDK.17"
        },
        "mac": {
            "node_check": "node --version",
            "npm_check": "npm --version",
            "java_check": "java -version",
            "install_node": "brew install node",
            "install_java": "brew install openjdk@17",
            "install_xcode": "xcode-select --install"
        },
        "linux": {
            "node_check": "node --version",
            "npm_check": "npm --version",
            "java_check": "java -version",
            "install_node": "curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash - && sudo apt-get install -y nodejs",
            "install_java": "sudo apt-get install openjdk-17-jdk"
        }
    }
    
    # Validation patterns
    VERSION_PATTERNS = {
        "node": r"v(\d+)\.(\d+)\.(\d+)",
        "npm": r"(\d+)\.(\d+)\.(\d+)",
        "java": r"(\d+)\.(\d+)\.(\d+)"
    }
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate that all required configuration is present"""
        if not cls.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is required")
        return True
