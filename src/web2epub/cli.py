"""
Command-line interface for Web2EPUB

Provides CLI functionality using Click with rich output formatting.
"""

import sys
from pathlib import Path
from typing import Optional, Union

import click
import requests
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from web2epub import __version__
from web2epub.core import Converter
from web2epub.epub import EPUBBuilder
from web2epub.logger import setup_logger

console = Console()


@click.group()
@click.version_option(version=__version__, prog_name="web2epub")
def cli():
    """
    Web2EPUB - Convert web pages (HTML/MHTML) to EPUB files.
    
    This tool converts saved web pages into well-structured EPUB
    files with original wording, images, metadata, and clean formatting.
    """
    pass


@cli.command()
@click.argument(
    "input_source",
    type=str,
)
@click.argument(
    "output_file",
    type=click.Path(path_type=Path),
    required=False,
)
@click.option(
    "--base-url",
    "-b",
    type=str,
    help="Base URL for resolving relative links (auto-detected for URLs)",
)
@click.option(
    "--author",
    "-a",
    type=str,
    help="Author name for the book",
)
@click.option(
    "--title",
    "-t",
    type=str,
    help="Title for the book (default: from HTML title or filename)",
)
@click.option(
    "--lang",
    "-l",
    type=str,
    default="en",
    help="Language code (default: en)",
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    help="Enable verbose output",
)
@click.option(
    "--quiet",
    "-q",
    is_flag=True,
    help="Suppress all output except errors",
)
def convert(
    input_source: str,
    output_file: Optional[Path],
    base_url: Optional[str],
    author: Optional[str],
    title: Optional[str],
    lang: str,
    verbose: bool,
    quiet: bool,
):
    """
    Convert HTML, MHTML file or URL to EPUB.
    
    INPUT_SOURCE: Path to the HTML/MHTML file OR a URL to fetch.
    
    OUTPUT_FILE: Path for the output EPUB file (default: input_file.epub).
    
    Examples:
    
        web2epub convert article.html book.epub
    
        web2epub convert page.mhtml -b https://example.com -a "John Doe"
    
        web2epub convert https://example.com/article book.epub
    
        web2epub convert https://nav.al/ai -a "Naval"
    """
    # Setup logging
    logger = setup_logger(verbose=verbose, quiet=quiet)
    
    # Detect if input is a URL or a file path
    is_url = input_source.startswith("http://") or input_source.startswith("https://")
    
    # Handle URL input
    if is_url:
        url = input_source
        logger.info(f"Fetching: {url}")
        
        try:
            response = requests.get(url, timeout=30, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }, verify=False)
            response.raise_for_status()
            html_content = response.text
        except requests.RequestException as e:
            console.print(f"[red]Error fetching URL:[/red] {e}")
            sys.exit(1)
        
        # Use URL as base_url if not provided
        if not base_url:
            base_url = url
        
        # Create a temporary file for the converter
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as tmp:
            tmp.write(html_content)
            tmp_path = Path(tmp.name)
        
        # Determine output file name from URL if not provided
        if not output_file:
            from urllib.parse import urlparse
            path = urlparse(url).path
            filename = Path(path).stem if path else "output"
            if not filename or filename == "/":
                filename = "output"
            output_file = Path(f"{filename}.epub")
        
        # Convert using the temp file
        converter = Converter()
        metadata, chapters, images = converter.convert(tmp_path, base_url)
        
        # Clean up temp file
        tmp_path.unlink()
    else:
        # Handle file input
        input_file = Path(input_source)
        
        if not input_file.exists():
            console.print(f"[red]Error:[/red] File not found: {input_file}")
            sys.exit(1)
        
        # Run conversion
        converter = Converter()
        metadata, chapters, images = converter.convert(input_file, base_url)
        
        # Determine output path
        if not output_file:
            output_file = input_file.with_suffix(".epub")
    
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
            transient=not verbose,
        ) as progress:
            # Conversion task
            task = progress.add_task("Converting...", total=None)
            
            # Apply CLI overrides
            if title:
                metadata.title = title
            if author:
                metadata.author = author
            if lang:
                metadata.language = lang
            
            progress.update(task, description="Building EPUB...")
            
            # Build EPUB
            epub = EPUBBuilder(metadata, chapters, images)
            epub.write(output_file)
            
            progress.update(task, description="Done!", completed=True)
        
        # Display result
        if not quiet:
            _display_result(output_file, metadata, chapters, images)
        
        console.print(f"[green]✓[/green] Created: {output_file}")
        
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        if verbose:
            raise
        sys.exit(1)


@cli.command()
@click.argument(
    "epub_file",
    type=click.Path(exists=True, path_type=Path),
)
def info(epub_file: Path):
    """
    Display information about an EPUB file.
    
    EPUB_FILE: Path to the EPUB file to inspect.
    
    Example:
    
        web2epub info book.epub
    """
    import zipfile
    
    try:
        with zipfile.ZipFile(epub_file, "r") as epub:
            # Read package document
            try:
                package = epub.read("OEBPS/content.opf").decode("utf-8")
            except KeyError:
                console.print("[red]Error:[/red] Invalid EPUB file")
                sys.exit(1)
            
            # Extract metadata
            console.print(f"\n[bold]EPUB Info:[/bold] {epub_file.name}\n")
            
            # List contents
            table = Table(title="File Contents")
            table.add_column("Size", style="cyan")
            table.add_column("Type", style="green")
            
            total_size = 0
            for info in epub.filelist:
                total_size += info.file_size
            
            console.print(f"Total files: {len(epub.filelist)}")
            console.print(f"Total size: {total_size:,} bytes")
            
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


def _display_result(
    output_file: Path,
    metadata,
    chapters: list,
    images: dict,
):
    """
    Display conversion result summary.
    
    | Parameter | Type | Required | Default | Description |
    |-----------|------|----------|---------|-------------|
    | output_file | Path | Yes | - | Output file path |
    | metadata | BookMetadata | Yes | - | Book metadata |
    | chapters | list | Yes | - | List of chapters |
    | images | dict | Yes | - | Dictionary of images |
    
    **Code location:** Lines 180-200
    """
    table = Table(title="Conversion Summary", show_header=False)
    table.add_column("Property", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("Title", metadata.title)
    if metadata.author:
        table.add_row("Author", metadata.author)
    table.add_row("Language", metadata.language)
    table.add_row("Chapters", str(len(chapters)))
    table.add_row("Images", str(len(images)))
    table.add_row("Output", str(output_file))
    
    console.print(table)


def main():
    """Main entry point for CLI."""
    cli()


if __name__ == "__main__":
    main()
