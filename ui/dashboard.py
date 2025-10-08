"""
Dashboard UI for React Native Environment Setup
"""
import time
from typing import Dict, Any, List, Optional
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.layout import Layout
from rich.live import Live
from rich.text import Text
from rich.align import Align
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn

from models import SetupRequest, SetupResult, SystemStatus
from crew_orchestrator import CrewOrchestrator
from error_handler import ErrorHandler
from recovery_manager import RecoveryManager

class SetupDashboard:
    """Dashboard for monitoring setup progress"""
    
    def __init__(self):
        self.console = Console()
        self.orchestrator = CrewOrchestrator()
        self.error_handler = ErrorHandler()
        self.recovery_manager = RecoveryManager()
        self.setup_request = None
        self.setup_result = None
        
    def display_dashboard(self, setup_request: SetupRequest):
        """Display the setup dashboard"""
        self.setup_request = setup_request
        
        # Create layout
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="status", size=3),
            Layout(name="progress", size=3),
            Layout(name="agents", size=6),
            Layout(name="output", ratio=1)
        )
        
        with Live(layout, refresh_per_second=2) as live:
            # Update header
            layout["header"].update(
                Panel.fit(
                    "[bold blue]React Native Environment Setup Dashboard[/bold blue]",
                    border_style="blue"
                )
            )
            
            # Update status
            layout["status"].update(
                Panel.fit(
                    "[bold green]Initializing...[/bold green]",
                    border_style="green"
                )
            )
            
            # Update progress
            layout["progress"].update(
                Panel.fit(
                    "Preparing agents...",
                    border_style="yellow"
                )
            )
            
            # Update agents status
            layout["agents"].update(
                self._create_agents_status_table()
            )
            
            # Update output
            layout["output"].update(
                Panel.fit(
                    "Starting setup process...",
                    border_style="blue"
                )
            )
            
            # Execute setup
            try:
                result = asyncio.run(self.orchestrator.execute_setup(setup_request))
                self.setup_result = result
                
                # Update final status
                self._update_final_status(layout, result)
                
            except Exception as e:
                self._update_error_status(layout, e)
    
    def _create_agents_status_table(self) -> Table:
        """Create agents status table"""
        table = Table(title="Agents Status")
        table.add_column("Agent", style="cyan")
        table.add_column("Status", style="green")
        table.add_column("Progress", style="yellow")
        
        agents = [
            ("OS Detection", "Ready", "0%"),
            ("Environment Validation", "Pending", "0%"),
            ("Setup Agent", "Pending", "0%"),
            ("Recovery Manager", "Ready", "0%")
        ]
        
        for agent, status, progress in agents:
            table.add_row(agent, status, progress)
        
        return table
    
    def _update_final_status(self, layout: Layout, result: SetupResult):
        """Update final status"""
        if result.success:
            layout["status"].update(
                Panel.fit(
                    "[bold green]Setup Completed Successfully![/bold green]",
                    border_style="green"
                )
            )
            
            layout["progress"].update(
                Panel.fit(
                    f"Project created at: {result.project_path}",
                    border_style="green"
                )
            )
            
            # Update agents status
            layout["agents"].update(
                self._create_completed_agents_table()
            )
            
            # Update output with results
            layout["output"].update(
                Panel.fit(
                    self._create_results_panel(result),
                    border_style="green"
                )
            )
            
        else:
            layout["status"].update(
                Panel.fit(
                    "[bold red]Setup Failed[/bold red]",
                    border_style="red"
                )
            )
            
            layout["progress"].update(
                Panel.fit(
                    "Check error messages below",
                    border_style="red"
                )
            )
            
            # Update output with error information
            layout["output"].update(
                Panel.fit(
                    self._create_error_panel(result),
                    border_style="red"
                )
            )
    
    def _update_error_status(self, layout: Layout, error: Exception):
        """Update error status"""
        layout["status"].update(
            Panel.fit(
                "[bold red]Setup Error[/bold red]",
                border_style="red"
            )
        )
        
        layout["progress"].update(
            Panel.fit(
                str(error),
                border_style="red"
            )
        )
        
        # Update output with error information
        layout["output"].update(
            Panel.fit(
                f"Error: {str(error)}\n\nRecovery suggestions will be displayed.",
                border_style="red"
            )
        )
    
    def _create_completed_agents_table(self) -> Table:
        """Create completed agents table"""
        table = Table(title="Agents Status - Completed")
        table.add_column("Agent", style="cyan")
        table.add_column("Status", style="green")
        table.add_column("Result", style="yellow")
        
        agents = [
            ("OS Detection", "Completed", "✓ System detected"),
            ("Environment Validation", "Completed", "✓ Dependencies checked"),
            ("Setup Agent", "Completed", "✓ Project created"),
            ("Recovery Manager", "Ready", "✓ No recovery needed")
        ]
        
        for agent, status, result in agents:
            table.add_row(agent, status, result)
        
        return table
    
    def _create_results_panel(self, result: SetupResult) -> str:
        """Create results panel content"""
        content = f"""
[bold green]Setup Completed Successfully![/bold green]

[bold]Project Information:[/bold]
• Project Path: {result.project_path or 'N/A'}
• Setup Method: {result.setup_method.value.upper()}
• Operating System: {result.operating_system.value.title()}
• Setup Time: {result.setup_time:.2f} seconds

[bold]Next Steps:[/bold]
"""
        
        if result.next_steps:
            for i, step in enumerate(result.next_steps, 1):
                content += f"• {step}\n"
        else:
            content += "• No additional steps required\n"
        
        return content
    
    def _create_error_panel(self, result: SetupResult) -> str:
        """Create error panel content"""
        content = f"""
[bold red]Setup Failed[/bold red]

[bold]Error Information:[/bold]
• Setup Method: {result.setup_method.value.upper()}
• Operating System: {result.operating_system.value.title()}
• Setup Time: {result.setup_time:.2f} seconds

[bold]Troubleshooting:[/bold]
"""
        
        if result.troubleshooting:
            for issue in result.troubleshooting:
                content += f"• {issue}\n"
        else:
            content += "• No specific troubleshooting information available\n"
        
        return content
    
    def display_environment_status(self):
        """Display current environment status"""
        self.console.print("[bold blue]Environment Status Check[/bold blue]")
        
        # Create status table
        table = Table(title="Environment Status")
        table.add_column("Component", style="cyan")
        table.add_column("Status", style="green")
        table.add_column("Version", style="yellow")
        table.add_column("Notes", style="blue")
        
        # Check Node.js
        node_status = self._check_nodejs()
        table.add_row("Node.js", node_status["status"], node_status["version"], node_status["notes"])
        
        # Check npm
        npm_status = self._check_npm()
        table.add_row("npm", npm_status["status"], npm_status["version"], npm_status["notes"])
        
        # Check Java
        java_status = self._check_java()
        table.add_row("Java", java_status["status"], java_status["version"], java_status["notes"])
        
        # Check Android SDK
        android_status = self._check_android_sdk()
        table.add_row("Android SDK", android_status["status"], android_status["version"], android_status["notes"])
        
        # Check Xcode (macOS)
        xcode_status = self._check_xcode()
        table.add_row("Xcode", xcode_status["status"], xcode_status["version"], xcode_status["notes"])
        
        self.console.print(table)
    
    def _check_nodejs(self) -> Dict[str, str]:
        """Check Node.js installation"""
        try:
            import subprocess
            result = subprocess.run(["node", "--version"], capture_output=True, text=True)
            if result.returncode == 0:
                version = result.stdout.strip()
                return {
                    "status": "✓ Installed",
                    "version": version,
                    "notes": "Ready for React Native"
                }
            else:
                return {
                    "status": "✗ Not Found",
                    "version": "N/A",
                    "notes": "Install Node.js 18+"
                }
        except:
            return {
                "status": "✗ Not Found",
                "version": "N/A",
                "notes": "Install Node.js 18+"
            }
    
    def _check_npm(self) -> Dict[str, str]:
        """Check npm installation"""
        try:
            import subprocess
            result = subprocess.run(["npm", "--version"], capture_output=True, text=True)
            if result.returncode == 0:
                version = result.stdout.strip()
                return {
                    "status": "✓ Installed",
                    "version": version,
                    "notes": "Package manager ready"
                }
            else:
                return {
                    "status": "✗ Not Found",
                    "version": "N/A",
                    "notes": "Install npm"
                }
        except:
            return {
                "status": "✗ Not Found",
                "version": "N/A",
                "notes": "Install npm"
            }
    
    def _check_java(self) -> Dict[str, str]:
        """Check Java installation"""
        try:
            import subprocess
            result = subprocess.run(["java", "-version"], capture_output=True, text=True)
            if result.returncode == 0:
                version = result.stderr.split('\n')[0]  # Java version is in stderr
                return {
                    "status": "✓ Installed",
                    "version": version,
                    "notes": "Java runtime ready"
                }
            else:
                return {
                    "status": "✗ Not Found",
                    "version": "N/A",
                    "notes": "Install Java 11+"
                }
        except:
            return {
                "status": "✗ Not Found",
                "version": "N/A",
                "notes": "Install Java 11+"
            }
    
    def _check_android_sdk(self) -> Dict[str, str]:
        """Check Android SDK installation"""
        import os
        android_home = os.environ.get("ANDROID_HOME")
        if android_home and os.path.exists(android_home):
            return {
                "status": "✓ Installed",
                "version": "SDK Found",
                "notes": f"Path: {android_home}"
            }
        else:
            return {
                "status": "✗ Not Found",
                "version": "N/A",
                "notes": "Install Android Studio"
            }
    
    def _check_xcode(self) -> Dict[str, str]:
        """Check Xcode installation (macOS only)"""
        try:
            import subprocess
            result = subprocess.run(["xcodebuild", "-version"], capture_output=True, text=True)
            if result.returncode == 0:
                version = result.stdout.split('\n')[0]
                return {
                    "status": "✓ Installed",
                    "version": version,
                    "notes": "iOS development ready"
                }
            else:
                return {
                    "status": "✗ Not Found",
                    "version": "N/A",
                    "notes": "Install Xcode from App Store"
                }
        except:
            return {
                "status": "✗ Not Found",
                "version": "N/A",
                "notes": "Install Xcode from App Store"
            }

# Import asyncio for the async calls
import asyncio
