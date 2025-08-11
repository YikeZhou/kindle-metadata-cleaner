#!/usr/bin/env python3

import sys
import shutil
from pathlib import Path
from difflib import SequenceMatcher

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.prompt import Prompt, Confirm

def longest_common_substring(s1, s2):
    """Find the length of the longest common substring between two strings using difflib."""
    if not s1 or not s2:
        return 0

    match = SequenceMatcher(None, s1, s2).find_longest_match()
    return match.size

def is_directory_empty(directory):
    """Check if a directory is empty (no files or subdirectories)."""
    try:
        return not any(directory.iterdir())
    except (PermissionError, OSError):
        return False  # Assume not empty if we can't access it

def main():
    console = Console()

    # Define the documents directory
    documents_dir = Path("/mnt/d/documents")

    if not documents_dir.exists():
        console.print(f"[red]Error: Directory '{documents_dir}' does not exist![/red]")
        sys.exit(1)

    if not documents_dir.is_dir():
        console.print(f"[red]Error: '{documents_dir}' is not a directory![/red]")
        sys.exit(1)

    # Define ebook file extensions
    ebook_extensions = {'.azw3', '.azw', '.pdf', '.txt', '.kfx', '.mobi'}

    # Get all ebook files, sorted by extension then name
    ebook_files = []
    for ext in sorted(ebook_extensions):
        files_with_ext = sorted(documents_dir.glob(f"*{ext}"))
        ebook_files.extend(files_with_ext)

    # Get all .sdr directories
    sdr_dirs = sorted(documents_dir.glob("*.sdr"))

    # Create a dictionary to track ebook metadata status
    # key: ebook path, value: list of matching metadata directories
    ebook_metadata_map = {}

    # Create a set to track which metadata directories are matched
    matched_sdr_dirs = set()

    # For each ebook file, find all matching metadata directories
    for ebook_file in ebook_files:
        ebook_stem = ebook_file.stem
        matching_dirs = []

        for sdr_dir in sdr_dirs:
            sdr_stem = sdr_dir.stem
            # Check if the length of the longest common substring > 1/2 length of ebook_stem
            lcs_length = longest_common_substring(ebook_stem, sdr_stem)
            threshold = len(ebook_stem) / 2

            if lcs_length > threshold:
                matching_dirs.append(sdr_dir)
                matched_sdr_dirs.add(sdr_dir)

        ebook_metadata_map[ebook_file] = matching_dirs

    # Find orphaned metadata directories (not matched to any ebook)
    orphaned_sdr_dirs = [d for d in sdr_dirs if d not in matched_sdr_dirs]

    # Find other files and directories (not ebooks, not .sdr)
    all_items = set(documents_dir.iterdir())
    ebook_set = set(ebook_files)
    sdr_set = set(sdr_dirs)
    other_items = all_items - ebook_set - sdr_set

    # Display results
    console.print(Panel.fit("Kindle Cleanup Report", style="bold blue"))

    # Ebook files with metadata status
    if ebook_files:
        table = Table(title="Ebook Files", show_header=True, header_style="bold magenta")
        table.add_column("Status", style="cyan", width=10)
        table.add_column("Filename", style="green")
        table.add_column("Extension", style="yellow")
        table.add_column("Metadata Count", style="blue")

        for ebook_file in ebook_files:
            matching_dirs = ebook_metadata_map[ebook_file]
            has_metadata = len(matching_dirs) > 0
            status = "✅" if has_metadata else "❌"
            metadata_count = len(matching_dirs)
            table.add_row(status, ebook_file.stem, ebook_file.suffix, str(metadata_count))

        console.print(table)
    else:
        console.print("[yellow]No ebook files found.[/yellow]")

    console.print()  # Empty line for spacing

    # Orphaned metadata directories (only mentioned in summary, details shown in cleanup options)
    if orphaned_sdr_dirs:
        console.print(f"[yellow]Found {len(orphaned_sdr_dirs)} orphaned metadata directories (see cleanup options below)[/yellow]")
    else:
        console.print("[green]No orphaned metadata directories found![/green]")

    console.print()  # Empty line for spacing

    # Other files and directories
    if other_items:
        console.print("[bold blue]Other Files and Directories:[/bold blue]")
        for item in sorted(other_items):
            if item.is_dir():
                console.print(f"  [blue]📁 {item.name}[/blue]")
            else:
                console.print(f"  [blue]📄 {item.name}[/blue]")
    else:
        console.print("[yellow]No other files or directories found.[/yellow]")

    # Summary
    console.print()
    summary_text = Text()
    summary_text.append(f"Total ebooks: {len(ebook_files)}", style="green")
    summary_text.append(" | ")
    summary_text.append(f"Metadata directories: {len(sdr_dirs)}", style="cyan")
    summary_text.append(" | ")
    summary_text.append(f"Orphaned metadata: {len(orphaned_sdr_dirs)}", style="red")
    summary_text.append(" | ")
    summary_text.append(f"Other items: {len(other_items)}", style="blue")

    console.print(Panel(summary_text, title="Summary", style="bold"))

    # Interactive cleanup prompt
    if orphaned_sdr_dirs:
        console.print()  # Empty line for spacing
        console.print(Panel.fit("Cleanup Options", style="bold yellow"))

        # Check which orphaned directories are not empty
        non_empty_orphaned = [d for d in orphaned_sdr_dirs if not is_directory_empty(d)]
        empty_orphaned = [d for d in orphaned_sdr_dirs if is_directory_empty(d)]

        if non_empty_orphaned:
            console.print("[bold orange]⚠️  Non-empty orphaned directories (may contain data):[/bold orange]")
            for sdr_dir in non_empty_orphaned:
                console.print(f"  [orange]• {sdr_dir.name}[/orange]")
            console.print()

        if empty_orphaned:
            console.print("[green]Empty orphaned directories (safe to delete):[/green]")
            for sdr_dir in empty_orphaned:
                console.print(f"  [green]• {sdr_dir.name}[/green]")
            console.print()

        # Ask user what they want to do
        if Confirm.ask("Do you want to delete orphaned metadata directories?"):
            if non_empty_orphaned and empty_orphaned:
                choice = Prompt.ask(
                    "Choose deletion option",
                    choices=["empty", "all"],
                    default="empty"
                )

                if choice == "empty":
                    dirs_to_delete = empty_orphaned
                    console.print(f"[green]Will delete {len(empty_orphaned)} empty orphaned directories.[/green]")
                else:
                    dirs_to_delete = orphaned_sdr_dirs
                    console.print(f"[red]Will delete ALL {len(orphaned_sdr_dirs)} orphaned directories (including {len(non_empty_orphaned)} non-empty ones).[/red]")
            else:
                dirs_to_delete = orphaned_sdr_dirs
                console.print(f"[green]Will delete {len(orphaned_sdr_dirs)} orphaned directories.[/green]")

            # Confirm deletion
            if Confirm.ask("Proceed with deletion?"):
                deleted_count = 0
                failed_count = 0

                for sdr_dir in dirs_to_delete:
                    try:
                        shutil.rmtree(sdr_dir)
                        console.print(f"[green]✓ Deleted: {sdr_dir.name}[/green]")
                        deleted_count += 1
                    except Exception as e:
                        console.print(f"[red]✗ Failed to delete {sdr_dir.name}: {e}[/red]")
                        failed_count += 1

                console.print()
                if deleted_count > 0:
                    console.print(f"[green]Successfully deleted {deleted_count} directories.[/green]")
                if failed_count > 0:
                    console.print(f"[red]Failed to delete {failed_count} directories.[/red]")
            else:
                console.print("[yellow]Deletion cancelled.[/yellow]")
        else:
            console.print("[yellow]No directories were deleted.[/yellow]")

if __name__ == "__main__":
    main()

