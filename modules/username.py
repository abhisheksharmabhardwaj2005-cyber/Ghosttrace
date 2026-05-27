import requests
import concurrent.futures
import json
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from datetime import datetime

console = Console()

def load_platforms():
    with open("data/platforms.json") as f:
        return json.load(f)

def check_platform(name, url, username):
    target = url.format(username)
    try:
        r = requests.get(target, timeout=6, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept-Language": "en-US,en;q=0.9"
        }, allow_redirects=True)
        if r.status_code == 200:
            return (name, target, "FOUND")
        elif r.status_code == 404:
            return (name, target, "NOT FOUND")
        else:
            return (name, target, f"STATUS {r.status_code}")
    except requests.exceptions.Timeout:
        return (name, target, "TIMEOUT")
    except:
        return (name, target, "ERROR")

def search_username(username):
    platforms = load_platforms()
    results = []

    console.print(f"\n[bold cyan]👤 Username Search:[/] [yellow]{username}[/]")
    console.print(f"[dim]Checking {len(platforms)} platforms...[/]\n")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console
    ) as progress:
        task = progress.add_task("[cyan]Scanning platforms...", total=len(platforms))

        with concurrent.futures.ThreadPoolExecutor(max_workers=30) as executor:
            futures = {
                executor.submit(check_platform, name, url, username): name
                for name, url in platforms.items()
            }
            for future in concurrent.futures.as_completed(futures):
                results.append(future.result())
                progress.advance(task)

    # Separate found / not found
    found_results = [(n, u, s) for n, u, s in results if s == "FOUND"]
    other_results = [(n, u, s) for n, u, s in results if s != "FOUND"]

    # Found table
    if found_results:
        table = Table(title=f"✅ Found Accounts for: {username}", border_style="green")
        table.add_column("Platform", style="cyan", width=20)
        table.add_column("URL", style="blue")
        table.add_column("Status", style="green", width=12)
        for name, url, status in sorted(found_results):
            table.add_row(name, url, f"[green]{status}[/]")
        console.print(table)

    # Not found table (collapsed)
    not_found_table = Table(title="❌ Not Found / Errors", border_style="red")
    not_found_table.add_column("Platform", style="dim", width=20)
    not_found_table.add_column("Status", style="red", width=15)
    for name, url, status in sorted(other_results):
        not_found_table.add_row(name, f"[red]{status}[/]")
    console.print(not_found_table)

    console.print(f"\n[bold green]✅ Found on {len(found_results)}/{len(platforms)} platforms[/]")
    console.print(f"[dim]Scan completed at {datetime.now().strftime('%H:%M:%S')}[/]\n")

    # Auto save report
    save_report(username, found_results)
    return results

def save_report(username, found_results):
    import os
    os.makedirs("reports", exist_ok=True)
    filename = f"reports/{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(filename, "w") as f:
        f.write(f"GhostTrace Username Report\n")
        f.write(f"Username: {username}\n")
        f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Found on {len(found_results)} platforms\n\n")
        for name, url, status in sorted(found_results):
            f.write(f"[{status}] {name}: {url}\n")
    console.print(f"[dim]📄 Report saved: {filename}[/]")
