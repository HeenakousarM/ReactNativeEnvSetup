#!/usr/bin/env python3
"""
Demonstration script for React Native Environment Setup Multi-Agent System
"""
import os
import sys
import asyncio
from pathlib import Path

# Add the project root to the path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from models import SetupRequest, OperatingSystem, SetupMethod
from crew_orchestrator import CrewOrchestrator
from ui.interactive_setup import InteractiveSetup
from ui.dashboard import SetupDashboard
from error_handler import ErrorHandler
from recovery_manager import RecoveryManager

def demonstrate_system():
    """Demonstrate the multi-agent system capabilities"""
    print("🚀 React Native Environment Setup Multi-Agent System Demo")
    print("=" * 70)
    
    # Initialize components
    orchestrator = CrewOrchestrator()
    error_handler = ErrorHandler()
    recovery_manager = RecoveryManager()
    
    print("\n📋 System Components:")
    print("✓ CrewAI Orchestrator initialized")
    print("✓ Error Handler initialized")
    print("✓ Recovery Manager initialized")
    print("✓ Multi-Agent System ready")
    
    # Demonstrate OS detection
    print("\n🔍 OS Detection Agent Demo:")
    os_agent = orchestrator.agents["os_detection"]
    system_info = os_agent.get_system_info()
    print(f"✓ Detected OS: {system_info.operating_system}")
    print(f"✓ Architecture: {system_info.architecture}")
    print(f"✓ Platform: {system_info.platform}")
    
    # Demonstrate environment validation
    print("\n🔧 Environment Validation Agent Demo:")
    env_agent = orchestrator.agents["env_validation"]
    context = {"system_info": system_info.dict()}
    env_result = env_agent.execute(context)
    print(f"✓ Environment validation: {'Success' if env_result.success else 'Failed'}")
    
    # Demonstrate error handling
    print("\n🛠️ Error Handling Demo:")
    test_error = Exception("Test error for demonstration")
    error_result = error_handler.handle_error(test_error)
    print(f"✓ Error categorized: {error_result['error_info']['type']}")
    print(f"✓ Recovery strategy: {error_result['error_info']['recovery_strategy']}")
    
    # Demonstrate recovery
    print("\n🔄 Recovery Manager Demo:")
    recovery_result = recovery_manager.attempt_recovery(test_error, {})
    print(f"✓ Recovery attempted: {recovery_result['success']}")
    print(f"✓ Should continue: {recovery_result['should_continue']}")
    
    print("\n🎯 Multi-Agent System Features:")
    print("• Intelligent OS detection and validation")
    print("• Comprehensive environment checking")
    print("• Automated dependency installation")
    print("• Advanced error handling and recovery")
    print("• Real-time progress tracking")
    print("• Cross-platform compatibility")
    print("• Dynamic configuration adaptation")
    
    print("\n📊 Supported Platforms:")
    print("• Windows 10/11 (64-bit)")
    print("• macOS 10.15+ (Catalina or later)")
    print("• Linux (Ubuntu 18.04+ or equivalent)")
    
    print("\n🛠️ Setup Methods:")
    print("• React Native CLI (Full native development)")
    print("• Expo (Rapid development with managed workflow)")
    
    print("\n✨ Key Benefits:")
    print("• Automated setup process")
    print("• Intelligent error recovery")
    print("• Platform-specific optimizations")
    print("• Comprehensive validation")
    print("• User-friendly interface")
    print("• Extensible architecture")
    
    print("\n" + "=" * 70)
    print("🎉 Multi-Agent System Demo Complete!")
    print("Ready for React Native environment setup!")

def demonstrate_quick_setup():
    """Demonstrate quick setup process"""
    print("\n🚀 Quick Setup Demonstration")
    print("=" * 50)
    
    # Auto-detect OS
    import platform
    system = platform.system().lower()
    if system == "windows":
        os_name = "windows"
    elif system == "darwin":
        os_name = "mac"
    elif system == "linux":
        os_name = "linux"
    else:
        os_name = "mac"  # Default fallback
    
    print(f"Detected OS: {os_name.title()}")
    
    # Create setup request
    setup_request = SetupRequest(
        operating_system=OperatingSystem(os_name),
        setup_method=SetupMethod.CLI,
        project_name="DemoProject",
        target_directory=os.getcwd(),
        auto_install=True,
        verbose=False
    )
    
    print(f"Setup Method: {setup_request.setup_method.value.upper()}")
    print(f"Project Name: {setup_request.project_name}")
    print(f"Auto Install: {setup_request.auto_install}")
    
    print("\n📋 Setup Process:")
    print("1. OS Detection and Validation")
    print("2. Environment Requirements Check")
    print("3. Dependency Installation")
    print("4. Project Creation")
    print("5. Platform Configuration")
    print("6. Final Validation")
    
    print("\n🎯 This is a demonstration. To run actual setup:")
    print("python main.py setup")
    print("python run_setup.py")
    print("python main.py setup --method expo --project MyExpoApp")

def main():
    """Main demonstration function"""
    try:
        demonstrate_system()
        demonstrate_quick_setup()
        
        print("\n" + "=" * 70)
        print("🎯 Next Steps:")
        print("1. Set up your Gemini API key in .env file")
        print("2. Run: python main.py setup")
        print("3. Or run: python run_setup.py")
        print("4. For interactive mode: python run_setup.py interactive")
        print("5. For dashboard: python run_setup.py dashboard")
        
    except Exception as e:
        print(f"\n❌ Demo failed: {str(e)}")
        print("Please check your environment and try again.")

if __name__ == "__main__":
    main()
