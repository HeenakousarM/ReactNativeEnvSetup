#!/usr/bin/env python3
"""
Quick setup script for React Native Environment Setup Multi-Agent System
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

def main():
    """Main entry point for quick setup"""
    print("🚀 React Native Environment Setup Multi-Agent System")
    print("=" * 60)
    
    # Check if running in interactive mode
    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        # Run interactive setup
        setup = InteractiveSetup()
        setup.start_interactive_setup()
    elif len(sys.argv) > 1 and sys.argv[1] == "dashboard":
        # Run dashboard mode
        dashboard = SetupDashboard()
        dashboard.display_environment_status()
    else:
        # Run quick setup
        run_quick_setup()

def run_quick_setup():
    """Run quick setup with minimal interaction"""
    try:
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
        
        # Ask for setup method
        print("\nSetup Methods:")
        print("1. React Native CLI (Full native development)")
        print("2. Expo (Rapid development)")
        
        while True:
            choice = input("Select setup method (1-2): ").strip()
            if choice == "1":
                method = "cli"
                break
            elif choice == "2":
                method = "expo"
                break
            print("Invalid choice. Please select 1 or 2.")
        
        # Get project name
        project_name = input("Enter project name (default: MyReactNativeApp): ").strip()
        if not project_name:
            project_name = "MyReactNativeApp"
        
        # Create setup request
        setup_request = SetupRequest(
            operating_system=OperatingSystem(os_name),
            setup_method=SetupMethod(method),
            project_name=project_name,
            target_directory=os.getcwd(),
            auto_install=True,
            verbose=False
        )
        
        print(f"\nStarting {method.upper()} setup on {os_name.title()}...")
        print(f"Project: {project_name}")
        print("=" * 60)
        
        # Initialize orchestrator
        orchestrator = CrewOrchestrator()
        
        # Execute setup
        result = asyncio.run(orchestrator.execute_setup(setup_request))
        
        # Display results
        if result.success:
            print("\n✅ Setup Completed Successfully!")
            print(f"Project created at: {result.project_path}")
            print(f"Setup time: {result.setup_time:.2f} seconds")
            
            if result.next_steps:
                print("\nNext Steps:")
                for i, step in enumerate(result.next_steps, 1):
                    print(f"{i}. {step}")
        else:
            print("\n❌ Setup Failed")
            if result.troubleshooting:
                print("\nTroubleshooting:")
                for issue in result.troubleshooting:
                    print(f"• {issue}")
    
    except KeyboardInterrupt:
        print("\n⚠️ Setup cancelled by user")
    except Exception as e:
        print(f"\n❌ Setup failed: {str(e)}")
        print("Please check the error message and try again.")

if __name__ == "__main__":
    main()
