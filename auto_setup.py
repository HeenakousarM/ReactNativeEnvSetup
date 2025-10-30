#!/usr/bin/env python3
"""
Automatic setup script for React Native Environment Setup
Runs both Expo and CLI setups to demonstrate the system
"""
import asyncio
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from models import SetupRequest, OperatingSystem, SetupMethod
from crew_orchestrator import CrewOrchestrator
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

def get_clean_input(prompt: str) -> str:
    """Get clean input from user, handling line ending issues"""
    while True:
        try:
            user_input = input(prompt)
            
            # Simple cleanup - just strip whitespace
            user_input = user_input.strip()
            
            # If input is empty, continue the loop
            if not user_input:
                continue
                
            return user_input
        except (EOFError, KeyboardInterrupt):
            console.print("\n[red]Input cancelled. Exiting...[/red]")
            sys.exit(1)
        except Exception as e:
            console.print(f"\n[red]Input error: {e}. Please try again.[/red]")
            continue

async def run_setup(method, project_name, target_dir=".", auto_install=True, verbose=False):
    """Run setup for a specific method"""
    try:
        # Auto-detect OS
        import platform
        system = platform.system().lower()
        if system == "windows":
            os_choice = "windows"
        elif system == "darwin":
            os_choice = "mac"
        elif system == "linux":
            os_choice = "linux"
        else:
            os_choice = "mac"  # Default fallback
        
        # Create setup request
        setup_request = SetupRequest(
            operating_system=OperatingSystem(os_choice.lower()),
            setup_method=SetupMethod(method.lower()),
            project_name=project_name,
            target_directory=target_dir,
            auto_install=auto_install,
            verbose=verbose
        )
        
        # Display setup information
        console.print(f"\n[bold cyan]Setting up {method.upper()} project: {project_name}[/bold cyan]")
        
        # Initialize orchestrator
        orchestrator = CrewOrchestrator()
        
        # Execute setup
        result = await orchestrator.execute_setup(setup_request)
        
        return result
        
    except Exception as e:
        console.print(f"[red]Error in {method} setup: {str(e)}[/red]")
        return None

async def main():
    """Run user-selected React Native setup"""
    
    try:
        # Validate configuration
        Config.validate_config()
        
        console.print("\n[bold blue]🚀 React Native Environment Setup[/bold blue]")
        console.print("=" * 50)
        
        # Auto-detect OS
        import platform
        system = platform.system().lower()
        if system == "windows":
            os_choice = "windows"
        elif system == "darwin":
            os_choice = "mac"
        elif system == "linux":
            os_choice = "linux"
        else:
            os_choice = "mac"  # Default fallback
        
        console.print(f"[green]✓ Detected OS: {os_choice.title()}[/green]")
        console.print("[green]✓ Gemini API Key: Configured[/green]")
        console.print("[green]✓ Multi-Agent System: Ready[/green]")
        
        # Let user choose setup method
        console.print("\n[bold cyan]Choose your React Native development approach:[/bold cyan]")
        console.print("1. [green]Expo[/green] - Managed workflow (easier, faster setup)")
        console.print("   • Quick development and testing")
        console.print("   • Built-in tools and services")
        console.print("   • Easy deployment to app stores")
        console.print()
        console.print("2. [blue]React Native CLI[/blue] - Native development (full control)")
        console.print("   • Complete control over native code")
        console.print("   • Custom native modules")
        console.print("   • More complex but flexible")
        console.print()
        
        # Get user choice - NO DEFAULTS, user must choose
        while True:
            choice = get_clean_input("Enter your choice [1/2]: ")
            
            # More strict validation - only accept exactly "1" or "2"
            if choice == "1":
                break
            elif choice == "2":
                break
            else:
                console.print("[red]Please enter exactly 1 or 2[/red]")
                continue
        
        if choice == "1":
            method = "expo"
        else:
            method = "cli"
        
        # Get project name - NO DEFAULTS, user must enter
        while True:
            project_name = get_clean_input("Enter your project name: ")
            if project_name:
                break
            console.print("[red]Project name cannot be empty. Please enter a valid name.[/red]")
            continue
        
        # Get target directory - NO DEFAULTS, user must choose
        console.print("\n[bold cyan]Step 3: Project Location[/bold cyan]")
        while True:
            target_dir = get_clean_input("Enter target directory for your project: ")
            if target_dir:
                # Validate directory exists or can be created
                import os
                if os.path.exists(target_dir) or os.path.exists(os.path.dirname(target_dir)):
                    break
                else:
                    console.print(f"[red]Directory '{target_dir}' does not exist. Please enter a valid path.[/red]")
                    continue
            else:
                console.print("[red]Target directory cannot be empty. Please enter a valid path.[/red]")
                continue
        
        # Get auto-install preference - NO DEFAULTS, user must choose
        console.print("\n[bold cyan]Step 4: Installation Preferences[/bold cyan]")
        while True:
            auto_install_input = get_clean_input("Auto-install missing dependencies? [y/n]: ").lower()
            if auto_install_input in ["y", "yes", "n", "no"]:
                auto_install = auto_install_input in ["y", "yes"]
                break
            console.print("[red]Please enter y/yes or n/no[/red]")
            continue
        
        # Get verbose mode - NO DEFAULTS, user must choose
        while True:
            verbose_input = get_clean_input("Enable verbose output? [y/n]: ").lower()
            if verbose_input in ["y", "yes", "n", "no"]:
                verbose = verbose_input in ["y", "yes"]
                break
            console.print("[red]Please enter y/yes or n/no[/red]")
            continue
        
        # Run selected setup
        console.print(f"\n[bold yellow]Setting up {method.upper()} project: {project_name}[/bold yellow]")
        console.print(f"[yellow]Location: {target_dir}[/yellow]")
        result = await run_setup(method, project_name, target_dir, auto_install, verbose)
        
        # Display results
        if result:
            if result.success:
                console.print(Panel.fit(
                    f"[bold green]Setup Completed Successfully![/bold green]\n"
                    f"Method: {method.upper()}\n"
                    f"Project: {project_name}\n"
                    f"Location: {result.project_path or os.path.join(target_dir, project_name)}\n"
                    f"Time: {result.setup_time:.2f} seconds",
                    title="🎉 Setup Complete"
                ))
                
                if result.next_steps:
                    console.print("\n[bold cyan]Next Steps:[/bold cyan]")
                    for i, step in enumerate(result.next_steps, 1):
                        console.print(f"{i}. {step}")
            else:
                console.print(Panel.fit(
                    f"[bold red]Setup Failed[/bold red]\n"
                    f"Method: {method.upper()}\n"
                    f"Project: {project_name}\n"
                    f"Time: {result.setup_time:.2f} seconds",
                    title="❌ Setup Failed"
                ))
                
                if result.troubleshooting:
                    console.print("\n[bold red]Troubleshooting:[/bold red]")
                    for issue in result.troubleshooting:
                        console.print(f"• {issue}")
        else:
            console.print("[red]Setup failed to run properly[/red]")
        
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
