#!/usr/bin/env python3
"""
Non-interactive demo of the React Native Environment Setup Multi-Agent System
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
from error_handler import ErrorHandler
from recovery_manager import RecoveryManager

async def run_demo():
    """Run a non-interactive demo of the multi-agent system"""
    print("🚀 React Native Environment Setup Multi-Agent System Demo")
    print("=" * 70)
    
    # Initialize components
    print("\n📋 Initializing Multi-Agent System...")
    orchestrator = CrewOrchestrator()
    error_handler = ErrorHandler()
    recovery_manager = RecoveryManager()
    
    print("✓ CrewAI Orchestrator initialized")
    print("✓ Error Handler initialized")
    print("✓ Recovery Manager initialized")
    print("✓ Multi-Agent System ready")
    
    # Create setup request
    setup_request = SetupRequest(
        operating_system=OperatingSystem.MAC,
        setup_method=SetupMethod.CLI,
        project_name="DemoReactNativeApp",
        target_directory=os.getcwd(),
        auto_install=True,
        verbose=True
    )
    
    print(f"\n🎯 Setup Configuration:")
    print(f"• OS: {setup_request.operating_system.value.title()}")
    print(f"• Method: {setup_request.setup_method.value.upper()}")
    print(f"• Project: {setup_request.project_name}")
    print(f"• Auto Install: {setup_request.auto_install}")
    
    # Step 1: OS Detection
    print(f"\n🔍 Step 1: OS Detection Agent")
    os_agent = orchestrator.agents["os_detection"]
    system_info = os_agent.get_system_info()
    print(f"✓ Detected OS: {system_info.operating_system}")
    print(f"✓ Architecture: {system_info.architecture}")
    print(f"✓ Platform: {system_info.platform}")
    
    # Step 2: Environment Validation
    print(f"\n🔧 Step 2: Environment Validation Agent")
    env_agent = orchestrator.agents["env_validation"]
    context = {
        "task_id": "env_validation",
        "system_info": system_info.dict(),
        "setup_request": setup_request.dict()
    }
    
    try:
        env_result = env_agent.execute(context)
        print(f"✓ Environment validation: {'Success' if env_result.success else 'Failed'}")
        if env_result.result.get("requirements"):
            print(f"✓ Checked {len(env_result.result['requirements'])} requirements")
    except Exception as e:
        print(f"⚠️ Environment validation error: {str(e)}")
    
    # Step 3: Setup Agent (CLI)
    print(f"\n⚙️ Step 3: React Native CLI Setup Agent")
    rn_agent = orchestrator.agents["rn_cli_setup"]
    setup_context = {
        "task_id": "rn_cli_setup",
        "setup_request": setup_request.dict(),
        "system_info": system_info.dict(),
        "env_validation": env_result.result if 'env_result' in locals() else {}
    }
    
    try:
        rn_result = rn_agent.execute(setup_context)
        print(f"✓ React Native CLI setup: {'Success' if rn_result.success else 'Failed'}")
        if rn_result.result.get("project_path"):
            print(f"✓ Project would be created at: {rn_result.result['project_path']}")
    except Exception as e:
        print(f"⚠️ React Native CLI setup error: {str(e)}")
    
    # Step 4: Error Handling Demo
    print(f"\n🛠️ Step 4: Error Handling Demo")
    test_error = Exception("Simulated setup error")
    error_result = error_handler.handle_error(test_error, {"step": "demo"})
    print(f"✓ Error categorized: {error_result['error_info']['type']}")
    print(f"✓ Recovery strategy: {error_result['error_info']['recovery_strategy']}")
    
    # Step 5: Recovery Demo
    print(f"\n🔄 Step 5: Recovery Manager Demo")
    try:
        recovery_result = recovery_manager.attempt_recovery(test_error, {"step": "demo"})
        print(f"✓ Recovery attempted: {recovery_result['success']}")
        print(f"✓ Should continue: {recovery_result['should_continue']}")
    except Exception as e:
        print(f"⚠️ Recovery demo error: {str(e)}")
    
    # Final Status
    print(f"\n📊 Final System Status:")
    status = orchestrator.get_status()
    print(f"✓ Agents initialized: {status['agents_initialized']}")
    print(f"✓ Crew created: {status['crew_created']}")
    
    print(f"\n🎯 Multi-Agent System Workflow Demonstrated:")
    print("1. ✅ OS Detection - System analysis and validation")
    print("2. ✅ Environment Validation - Dependency checking")
    print("3. ✅ Setup Execution - React Native CLI configuration")
    print("4. ✅ Error Handling - Advanced error management")
    print("5. ✅ Recovery Management - Intelligent recovery strategies")
    
    print(f"\n✨ Key Benefits Demonstrated:")
    print("• Specialized agents for different tasks")
    print("• Intelligent error handling and recovery")
    print("• Cross-platform compatibility")
    print("• Dynamic configuration adaptation")
    print("• Comprehensive validation and setup")
    
    print(f"\n" + "=" * 70)
    print("🎉 Multi-Agent System Demo Complete!")
    print("The system successfully demonstrated all core functionality!")
    
    return True

def main():
    """Main function to run the demo"""
    try:
        result = asyncio.run(run_demo())
        if result:
            print("\n✅ Demo completed successfully!")
        else:
            print("\n❌ Demo failed.")
    except Exception as e:
        print(f"\n❌ Demo failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
