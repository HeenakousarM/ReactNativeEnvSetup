"""
Main entry point for the React Native Environment Setup Multi-Agent System
"""
import asyncio
import sys
import os
import time
from typing import Optional
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich import print as rprint
import typer

from config import Config
from models import SetupRequest, OperatingSystem, SetupMethod
from crew_orchestrator import CrewOrchestrator

# Initialize Typer app
app = typer.Typer(help="React Native Environment Setup Multi-Agent System")
console = Console()

@app.command()
def setup(
    os: Optional[str] = typer.Option(None, "--os", "-o", help="Operating system (windows/mac/linux)"),
    method: str = typer.Option("cli", "--method", "-m", help="Setup method (cli/expo)"),
    project_name: Optional[str] = typer.Option(None, "--project", "-p", help="Project name"),
    target_dir: Optional[str] = typer.Option(None, "--dir", "-d", help="Target directory"),
    auto_install: bool = typer.Option(True, "--auto-install/--no-auto-install", help="Auto-install missing dependencies"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Verbose output")
):
    """Set up React Native development environment"""
    
    try:
        # Validate configuration
        Config.validate_config()
        
        # Create setup request
        setup_request = create_setup_request(os, method, project_name, target_dir, auto_install, verbose)
        
        # Display setup information
        display_setup_info(setup_request)
        
        # Confirm setup
        if not Confirm.ask("Do you want to proceed with the setup?"):
            console.print("[yellow]Setup cancelled by user[/yellow]")
            return
        
        # Initialize orchestrator
        orchestrator = CrewOrchestrator()
        
        # Execute setup
        console.print("\n[bold blue]Starting React Native Environment Setup...[/bold blue]")
        result = asyncio.run(orchestrator.execute_setup(setup_request))
        
        # Display results
        display_setup_results(result)
        
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        sys.exit(1)

@app.command()
def interactive():
    """Interactive React Native environment setup with guided configuration"""
    try:
        # Validate configuration
        Config.validate_config()
        
        console.print("\n[bold blue]🚀 React Native Environment Setup - Interactive Mode[/bold blue]")
        console.print("=" * 60)
        
        # Get operating system
        console.print("\n[bold cyan]Step 1: Operating System Detection[/bold cyan]")
        os_choice = Prompt.ask(
            "Select your operating system",
            choices=["mac", "windows", "linux"],
            default="mac"
        )
        
        # Get setup method
        console.print("\n[bold cyan]Step 2: Choose Setup Method[/bold cyan]")
        console.print("Choose your React Native development approach:")
        console.print("• [green]expo[/green] - Managed workflow (easier, faster setup)")
        console.print("• [blue]cli[/blue] - Native development (full control, more complex)")
        
        method_choice = Prompt.ask(
            "Select setup method",
            choices=["expo", "cli"],
            default="expo"
        )
        
        # Get project name
        console.print("\n[bold cyan]Step 3: Project Configuration[/bold cyan]")
        project_name = Prompt.ask(
            "Enter your project name",
            default="MyReactNativeApp"
        )
        
        # Get target directory
        target_dir = Prompt.ask(
            "Enter target directory (press Enter for current directory)",
            default="."
        )
        
        # Get auto-install preference
        console.print("\n[bold cyan]Step 4: Installation Preferences[/bold cyan]")
        auto_install = Confirm.ask(
            "Auto-install missing dependencies?",
            default=True
        )
        
        # Get verbose mode
        verbose = Confirm.ask(
            "Enable verbose output?",
            default=False
        )
        
        # Create setup request
        setup_request = SetupRequest(
            operating_system=OperatingSystem(os_choice.lower()),
            setup_method=SetupMethod(method_choice.lower()),
            project_name=project_name,
            target_directory=target_dir,
            auto_install=auto_install,
            verbose=verbose
        )
        
        # Display setup information
        display_setup_info(setup_request)
        
        # Confirm setup
        if not Confirm.ask("\nDo you want to proceed with the setup?"):
            console.print("[yellow]Setup cancelled by user[/yellow]")
            return
        
        # Initialize orchestrator
        orchestrator = CrewOrchestrator()
        
        # Execute setup
        console.print("\n[bold blue]Starting React Native Environment Setup...[/bold blue]")
        result = asyncio.run(orchestrator.execute_setup(setup_request))
        
        # Display results
        display_setup_results(result)
        
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        sys.exit(1)

@app.command()
def check():
    """Check current environment status"""
    try:
        console.print("[bold blue]Checking React Native Environment...[/bold blue]")
        
        # Initialize orchestrator
        orchestrator = CrewOrchestrator()
        
        # Check OS
        os_result = orchestrator.agents["os_detection"].execute({"task_id": "os_check"})
        console.print(f"[green]✓ OS Detection: {os_result.success}[/green]")
        
        # Check environment
        env_result = orchestrator.agents["env_validation"].execute({
            "task_id": "env_check",
            "system_info": os_result.result
        })
        console.print(f"[green]✓ Environment Validation: {env_result.success}[/green]")
        
        # Display status
        display_environment_status(env_result.result)
        
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        sys.exit(1)

@app.command()
def doctor():
    """Run comprehensive environment diagnostics"""
    try:
        console.print("[bold blue]Running React Native Environment Diagnostics...[/bold blue]")
        
        # Initialize orchestrator
        orchestrator = CrewOrchestrator()
        
        # Run diagnostics
        os_result = orchestrator.agents["os_detection"].execute({"task_id": "os_diagnostics"})
        env_result = orchestrator.agents["env_validation"].execute({
            "task_id": "env_diagnostics",
            "system_info": os_result.result
        })
        
        # Display diagnostics
        display_diagnostics(os_result.result, env_result.result)
        
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        sys.exit(1)

def create_setup_request(os: Optional[str], method: str, project_name: Optional[str], 
                         target_dir: Optional[str], auto_install: bool, verbose: bool) -> SetupRequest:
    """Create setup request from command line arguments"""
    
    # Validate OS
    if os and os.lower() not in ["windows", "mac", "linux"]:
        raise ValueError("Invalid OS. Must be windows, mac, or linux")
    
    # Validate method
    if method.lower() not in ["cli", "expo"]:
        raise ValueError("Invalid method. Must be cli or expo")
    
    # Auto-detect OS if not provided
    if not os:
        import platform
        system = platform.system().lower()
        if system == "windows":
            os = "windows"
        elif system == "darwin":
            os = "mac"
        elif system == "linux":
            os = "linux"
        else:
            os = "mac"  # Default fallback
    
    return SetupRequest(
        operating_system=OperatingSystem(os.lower()),
        setup_method=SetupMethod(method.lower()),
        project_name=project_name,
        target_directory=target_dir,
        auto_install=auto_install,
        verbose=verbose
    )

def display_setup_info(setup_request: SetupRequest):
    """Display setup information"""
    table = Table(title="Setup Configuration")
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("Operating System", setup_request.operating_system.value.title())
    table.add_row("Setup Method", setup_request.setup_method.value.upper())
    table.add_row("Project Name", setup_request.project_name or "Default")
    table.add_row("Target Directory", setup_request.target_directory or "Current Directory")
    table.add_row("Auto Install", "Yes" if setup_request.auto_install else "No")
    table.add_row("Verbose", "Yes" if setup_request.verbose else "No")
    
    console.print(table)

def display_setup_results(result):
    """Display setup results"""
    if result.success:
        console.print(Panel.fit(
            f"[bold green]Setup Completed Successfully![/bold green]\n"
            f"Time: {result.setup_time:.2f} seconds\n"
            f"Project: {result.project_path or 'N/A'}",
            title="Setup Complete"
        ))
        
        if result.next_steps:
            console.print("\n[bold blue]Next Steps:[/bold blue]")
            for i, step in enumerate(result.next_steps, 1):
                console.print(f"{i}. {step}")
    else:
        console.print(Panel.fit(
            f"[bold red]Setup Failed[/bold red]\n"
            f"Time: {result.setup_time:.2f} seconds",
            title="Setup Failed"
        ))
        
        if result.troubleshooting:
            console.print("\n[bold red]Troubleshooting:[/bold red]")
            for issue in result.troubleshooting:
                console.print(f"• {issue}")

def display_environment_status(env_result):
    """Display environment status"""
    requirements = env_result.get("requirements", [])
    
    table = Table(title="Environment Status")
    table.add_column("Requirement", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Version", style="yellow")
    
    for req in requirements:
        status = "✓ Installed" if req.get("installed") else "✗ Missing"
        version = req.get("version", "N/A")
        table.add_row(req.get("name", "Unknown"), status, version)
    
    console.print(table)

def display_diagnostics(os_result, env_result):
    """Display comprehensive diagnostics"""
    console.print("\n[bold blue]System Information:[/bold blue]")
    system_info = os_result.get("system_info", {})
    console.print(f"OS: {system_info.get('operating_system', 'Unknown')}")
    console.print(f"Architecture: {system_info.get('architecture', 'Unknown')}")
    console.print(f"Platform: {system_info.get('platform', 'Unknown')}")
    
    console.print("\n[bold blue]Environment Status:[/bold blue]")
    display_environment_status(env_result)
    
    # Display recommendations
    recommendations = env_result.get("recommendations", [])
    if recommendations:
        console.print("\n[bold yellow]Recommendations:[/bold yellow]")
        for rec in recommendations:
            console.print(f"• {rec}")

if __name__ == "__main__":
    app()
