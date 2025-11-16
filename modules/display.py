"""Console display module for the Gym Information Collector application."""

from typing import List, Optional
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from modules.models import GymData


class ConsoleDisplay:
    """Handles formatted console output using rich library."""
    
    def __init__(self):
        """Initialize the console display with rich console."""
        self.console = Console()
    
    def show_progress(self, current: int, total: int, gym_name: str):
        """
        Display progress indicator for gym processing.
        
        Args:
            current: Current gym number being processed
            total: Total number of gyms to process
            gym_name: Name of the gym currently being processed
        
        Requirements: 3.1, 3.4
        """
        progress_text = f"[{current}/{total}] Processing: {gym_name}"
        self.console.print(f"[cyan]{progress_text}[/cyan]")
    
    def show_gym_info(self, gym_data: GymData):
        """
        Display formatted gym information in a readable card layout.
        
        Args:
            gym_data: GymData object containing gym information
        
        Requirements: 3.2, 3.3
        """
        # Create a table for the gym information
        table = Table(show_header=False, box=None, padding=(0, 1))
        table.add_column("Field", style="bold cyan", width=20)
        table.add_column("Value", style="white")
        
        # Add rows for each field
        table.add_row("Name", gym_data.name)
        table.add_row("Address", gym_data.address)
        table.add_row("Phone", self._format_field(gym_data.phone))
        table.add_row("Website", self._format_field(gym_data.website))
        table.add_row("Hours", self._format_field(gym_data.hours))
        
        # Format amenities list
        if gym_data.amenities:
            amenities_str = ", ".join(gym_data.amenities)
            table.add_row("Amenities", amenities_str)
        else:
            table.add_row("Amenities", self._format_field(None))
        
        table.add_row("Pricing", self._format_field(gym_data.pricing))
        
        # Format rating
        if gym_data.rating is not None:
            rating_str = f"{gym_data.rating:.1f}"
            if gym_data.review_count is not None:
                rating_str += f" ({gym_data.review_count} reviews)"
            table.add_row("Rating", rating_str)
        else:
            table.add_row("Rating", self._format_field(None))
        
        table.add_row("Reviews", self._format_field(gym_data.reviews_summary))
        
        # Display in a panel
        panel = Panel(table, title=f"[bold green]{gym_data.name}[/bold green]", border_style="green")
        self.console.print(panel)
        self.console.print()  # Add spacing
    
    def show_summary(self, total_gyms: int, successful: int, failed: int, 
                    csv_path: Optional[str] = None, pdf_path: Optional[str] = None):
        """
        Display final summary statistics.
        
        Args:
            total_gyms: Total number of gyms found
            successful: Number of gyms successfully collected
            failed: Number of gyms that failed to collect
            csv_path: Path to exported CSV file (optional)
            pdf_path: Path to exported PDF file (optional)
        
        Requirements: 3.4
        """
        self.console.print("\n" + "="*60)
        self.console.print("[bold cyan]Summary[/bold cyan]")
        self.console.print("="*60)
        
        # Create summary table
        summary_table = Table(show_header=False, box=None)
        summary_table.add_column("Metric", style="bold")
        summary_table.add_column("Count", justify="right")
        
        summary_table.add_row("Total gyms found", str(total_gyms))
        summary_table.add_row("Successfully collected", f"[green]{successful}[/green]")
        
        if failed > 0:
            summary_table.add_row("Failed to collect", f"[red]{failed}[/red]")
        else:
            summary_table.add_row("Failed to collect", f"[green]{failed}[/green]")
        
        self.console.print(summary_table)
        
        # Display export file paths if provided
        if csv_path or pdf_path:
            self.console.print("\n[bold cyan]Export Files:[/bold cyan]")
            if csv_path:
                self.console.print(f"  CSV: [green]{csv_path}[/green]")
            if pdf_path:
                self.console.print(f"  PDF: [green]{pdf_path}[/green]")
        
        self.console.print("="*60 + "\n")
    
    def show_error(self, message: str):
        """
        Display an error message.
        
        Args:
            message: Error message to display
        """
        self.console.print(f"[bold red]Error:[/bold red] {message}")
    
    def show_warning(self, message: str):
        """
        Display a warning message.
        
        Args:
            message: Warning message to display
        """
        self.console.print(f"[bold yellow]Warning:[/bold yellow] {message}")
    
    def show_success(self, message: str):
        """
        Display a success message.
        
        Args:
            message: Success message to display
        """
        self.console.print(f"[bold green]Success:[/bold green] {message}")
    
    def show_info(self, message: str):
        """
        Display an informational message.
        
        Args:
            message: Info message to display
        """
        self.console.print(f"[cyan]{message}[/cyan]")
    
    def _format_field(self, value: Optional[str]) -> str:
        """
        Format a field value, handling None/empty values gracefully.
        
        Args:
            value: Field value to format
        
        Returns:
            Formatted string with "Not Available" for missing data
        """
        if value is None or (isinstance(value, str) and not value.strip()):
            return "[dim]Not Available[/dim]"
        return str(value)
