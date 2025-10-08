"""
Interactive Setup UI for React Native Environment Setup
"""
import os
import sys
from typing import Dict, Any, List, Optional
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm, IntPrompt
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.layout import Layout
from rich.live import Live
from rich.text import Text
from rich.align import Align

from models import SetupRequest, OperatingSystem, SetupMethod
from crew_orchestrator import CrewOrchestrator
from error_handler import ErrorHandler
from recovery_manager import RecoveryManager

class InteractiveSetup:
    """Interactive setup interface for React Native environment"""
    
    def __init__(self):
        self.console = Console()
        self.orchestrator = CrewOrchestrator()
        self.error_handler = ErrorHandler()
        self.recovery_manager = RecoveryManager()
        self.setup_request = None
        
    def start_interactive_setup(self):
        """Start the interactive setup process"""
        try:
            # Display welcome message
            self._display_welcome()
            
            # Get user preferences
            self._get_user_preferences()
            
            # Confirm setup configuration
            if not self._confirm_setup():
                self.console.print("[yellow]Setup cancelled by user[/yellow]")
                return
            
            # Execute setup
            self._execute_setup()
            
        except KeyboardInterrupt:
            self.console.print("\n[yellow]Setup cancelled by user[/yellow]")
        except Exception as e:
            self.console.print(f"[red]Setup failed: {str(e)}[/red]")
            self._handle_setup_error(e)
    
    def _display_welcome(self):
        """Display welcome message and system information"""
        welcome_text = """
        🚀 React Native Environment Setup Multi-Agent System
        
        This system will help you set up a complete React Native development
        environment on your system. The multi-agent system will:
        
        • Detect your operating system and validate compatibility
        • Check and install required dependencies
        • Set up React Native CLI or Expo development environment
        • Configure platform-specific settings
        • Validate the complete setup
        
        The system uses advanced AI agents to ensure a robust and dynamic setup process.
        """
        
        self.console.print(Panel.fit(
            welcome_text,
            title="Welcome",
            border_style="blue"
        ))
    
    def _get_user_preferences(self):
        """Get user preferences for setup"""
        # Operating System Selection
        os_choice = self._select_operating_system()
        
        # Setup Method Selection
        method_choice = self._select_setup_method()
        
        # Project Configuration
        project_config = self._get_project_configuration()
        
        # Advanced Options
        advanced_options = self._get_advanced_options()
        
        # Create setup request
        self.setup_request = SetupRequest(
            operating_system=os_choice,
            setup_method=method_choice,
            project_name=project_config["project_name"],
            target_directory=project_config["target_directory"],
            auto_install=advanced_options["auto_install"],
            verbose=advanced_options["verbose"]
        )
    
    def _select_operating_system(self) -> OperatingSystem:
        """Select operating system"""
        self.console.print("\n[bold blue]Operating System Selection[/bold blue]")
        
        # Auto-detect OS
        import platform
        system = platform.system().lower()
        detected_os = None
        
        if system == "windows":
            detected_os = "windows"
        elif system == "darwin":
            detected_os = "mac"
        elif system == "linux":
            detected_os = "linux"
        
        if detected_os:
            self.console.print(f"[green]Detected OS: {detected_os.title()}[/green]")
            if Confirm.ask("Use detected operating system?"):
                return OperatingSystem(detected_os)
        
        # Manual selection
        os_options = ["windows", "mac", "linux"]
        os_table = Table(title="Available Operating Systems")
        os_table.add_column("Option", style="cyan")
        os_table.add_column("Description", style="green")
        
        os_table.add_row("1", "Windows 10/11 (64-bit)")
        os_table.add_row("2", "macOS 10.15+ (Catalina or later)")
        os_table.add_row("3", "Linux (Ubuntu 18.04+ or equivalent)")
        
        self.console.print(os_table)
        
        while True:
            choice = IntPrompt.ask("Select operating system (1-3)", default=1)
            if 1 <= choice <= 3:
                return OperatingSystem(os_options[choice - 1])
            self.console.print("[red]Invalid choice. Please select 1-3.[/red]")
    
    def _select_setup_method(self) -> SetupMethod:
        """Select setup method"""
        self.console.print("\n[bold blue]Setup Method Selection[/bold blue]")
        
        method_table = Table(title="Available Setup Methods")
        method_table.add_column("Option", style="cyan")
        method_table.add_column("Method", style="green")
        method_table.add_column("Description", style="yellow")
        
        method_table.add_row("1", "CLI", "React Native CLI - Full native development")
        method_table.add_row("2", "Expo", "Expo - Rapid development with managed workflow")
        
        self.console.print(method_table)
        
        while True:
            choice = IntPrompt.ask("Select setup method (1-2)", default=1)
            if choice == 1:
                return SetupMethod.CLI
            elif choice == 2:
                return SetupMethod.EXPO
            self.console.print("[red]Invalid choice. Please select 1-2.[/red]")
    
    def _get_project_configuration(self) -> Dict[str, Any]:
        """Get project configuration"""
        self.console.print("\n[bold blue]Project Configuration[/bold blue]")
        
        # Project name
        project_name = Prompt.ask(
            "Enter project name",
            default="MyReactNativeApp"
        )
        
        # Target directory
        target_directory = Prompt.ask(
            "Enter target directory",
            default=os.getcwd()
        )
        
        # Validate target directory
        if not os.path.exists(target_directory):
            if Confirm.ask(f"Directory {target_directory} does not exist. Create it?"):
                os.makedirs(target_directory, exist_ok=True)
            else:
                target_directory = os.getcwd()
                self.console.print(f"[yellow]Using current directory: {target_directory}[/yellow]")
        
        return {
            "project_name": project_name,
            "target_directory": target_directory
        }
    
    def _get_advanced_options(self) -> Dict[str, Any]:
        """Get advanced options"""
        self.console.print("\n[bold blue]Advanced Options[/bold blue]")
        
        auto_install = Confirm.ask(
            "Auto-install missing dependencies?",
            default=True
        )
        
        verbose = Confirm.ask(
            "Enable verbose output?",
            default=False
        )
        
        return {
            "auto_install": auto_install,
            "verbose": verbose
        }
    
    def _confirm_setup(self) -> bool:
        """Confirm setup configuration"""
        self.console.print("\n[bold blue]Setup Configuration Summary[/bold blue]")
        
        config_table = Table(title="Configuration Summary")
        config_table.add_column("Setting", style="cyan")
        config_table.add_column("Value", style="green")
        
        config_table.add_row("Operating System", self.setup_request.operating_system.value.title())
        config_table.add_row("Setup Method", self.setup_request.setup_method.value.upper())
        config_table.add_row("Project Name", self.setup_request.project_name or "Default")
        config_table.add_row("Target Directory", self.setup_request.target_directory or "Current Directory")
        config_table.add_row("Auto Install", "Yes" if self.setup_request.auto_install else "No")
        config_table.add_row("Verbose", "Yes" if self.setup_request.verbose else "No")
        
        self.console.print(config_table)
        
        return Confirm.ask("\nProceed with setup?")
    
    def _execute_setup(self):
        """Execute the setup process"""
        self.console.print("\n[bold blue]Starting Setup Process...[/bold blue]")
        
        # Create progress layout
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="progress", size=3),
            Layout(name="status", size=3),
            Layout(name="output", ratio=1)
        )
        
        with Live(layout, refresh_per_second=4) as live:
            # Update header
            layout["header"].update(
                Panel.fit(
                    "[bold blue]React Native Environment Setup[/bold blue]",
                    border_style="blue"
                )
            )
            
            # Update progress
            layout["progress"].update(
                Panel.fit(
                    "[bold green]Initializing...[/bold green]",
                    border_style="green"
                )
            )
            
            # Update status
            layout["status"].update(
                Panel.fit(
                    "Preparing agents...",
                    border_style="yellow"
                )
            )
            
            # Execute setup
            try:
                result = asyncio.run(self.orchestrator.execute_setup(self.setup_request))
                
                # Update final status
                if result.success:
                    layout["progress"].update(
                        Panel.fit(
                            "[bold green]Setup Completed Successfully![/bold green]",
                            border_style="green"
                        )
                    )
                    layout["status"].update(
                        Panel.fit(
                            f"Project created at: {result.project_path}",
                            border_style="green"
                        )
                    )
                else:
                    layout["progress"].update(
                        Panel.fit(
                            "[bold red]Setup Failed[/bold red]",
                            border_style="red"
                        )
                    )
                    layout["status"].update(
                        Panel.fit(
                            "Check error messages above",
                            border_style="red"
                        )
                    )
                
                # Display results
                self._display_setup_results(result)
                
            except Exception as e:
                layout["progress"].update(
                    Panel.fit(
                        "[bold red]Setup Error[/bold red]",
                        border_style="red"
                    )
                )
                layout["status"].update(
                    Panel.fit(
                        str(e),
                        border_style="red"
                    )
                )
                self._handle_setup_error(e)
    
    def _display_setup_results(self, result):
        """Display setup results"""
        if result.success:
            self.console.print("\n[bold green]Setup Completed Successfully![/bold green]")
            
            # Display project information
            if result.project_path:
                self.console.print(f"[green]Project created at: {result.project_path}[/green]")
            
            # Display next steps
            if result.next_steps:
                self.console.print("\n[bold blue]Next Steps:[/bold blue]")
                for i, step in enumerate(result.next_steps, 1):
                    self.console.print(f"{i}. {step}")
            
            # Display setup time
            self.console.print(f"\n[dim]Setup completed in {result.setup_time:.2f} seconds[/dim]")
            
        else:
            self.console.print("\n[bold red]Setup Failed[/bold red]")
            
            # Display troubleshooting information
            if result.troubleshooting:
                self.console.print("\n[bold red]Troubleshooting:[/bold red]")
                for issue in result.troubleshooting:
                    self.console.print(f"• {issue}")
    
    def _handle_setup_error(self, error: Exception):
        """Handle setup errors"""
        self.console.print(f"\n[bold red]Setup Error: {str(error)}[/bold red]")
        
        # Attempt recovery
        recovery_result = self.recovery_manager.attempt_recovery(error, {
            "setup_request": self.setup_request.dict() if self.setup_request else {}
        })
        
        if recovery_result["should_continue"]:
            self.console.print("[yellow]Recovery attempted. You may try again.[/yellow]")
        else:
            self.console.print("[red]Manual intervention required.[/red]")
        
        # Display recovery suggestions
        self.recovery_manager.display_recovery_summary()
    
    def run_quick_setup(self, os_name: str = None, method: str = "cli", project_name: str = None):
        """Run quick setup with minimal interaction"""
        try:
            # Auto-detect OS if not provided
            if not os_name:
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
            
            # Create setup request
            self.setup_request = SetupRequest(
                operating_system=OperatingSystem(os_name),
                setup_method=SetupMethod(method),
                project_name=project_name or "MyReactNativeApp",
                target_directory=os.getcwd(),
                auto_install=True,
                verbose=False
            )
            
            # Execute setup
            self.console.print(f"[bold blue]Quick setup: {method.upper()} on {os_name.title()}[/bold blue]")
            result = asyncio.run(self.orchestrator.execute_setup(self.setup_request))
            
            # Display results
            self._display_setup_results(result)
            
        except Exception as e:
            self.console.print(f"[red]Quick setup failed: {str(e)}[/red]")
            self._handle_setup_error(e)

# Import asyncio for the async calls
import asyncio
