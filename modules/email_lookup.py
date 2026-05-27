import requests
import dns.resolver
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

def lookup_email(email):
    console.print(f"\n[bold cyan]📧 Email Lookup:[/] [yellow]{email}[/]\n")

    try:
        domain = email.split("@")[1]
    except:
        console.print("[red]Invalid email format![/]")
        return

    # 1. Domain MX / DNS info
    dns_info(domain)

    # 2. Breach check
    breach_check(email)

    # 3. Disposable email check
    disposable_check(domain)

    # 4. Email reputation
    reputation_check(email)

def dns_info(domain):
    table = Table(title=f"📡 Domain Info: {domain}", border_style="cyan")
    table.add_column("Type", style="cyan", width=12)
    table.add_column("Value", style="yellow")

    for rtype in ["A", "MX", "TXT"]:
        try:
            answers = dns.resolver.resolve(domain, rtype)
            for r in answers:
                table.add_row(rtype, str(r))
        except:
            table.add_row(rtype, "[dim]Not found[/]")

    # SPF / DMARC
    for record, rtype in [("SPF", "TXT"), ("DMARC", "TXT")]:
        try:
            q = "_dmarc." + domain if record == "DMARC" else domain
            answers = dns.resolver.resolve(q, "TXT")
            for r in answers:
                val = str(r)
                if record == "SPF" and "spf" in val.lower():
                    table.add_row("SPF", val[:80])
                elif record == "DMARC" and "dmarc" in val.lower():
                    table.add_row("DMARC", val[:80])
        except:
            pass

    console.print(table)

def breach_check(email):
    """HaveIBeenPwned - free endpoint (no key for basic)"""
    try:
        r = requests.get(
            f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}",
            headers={"User-Agent": "GhostTrace-OSINT", "hibp-api-key": ""},
            timeout=6
        )
        if r.status_code == 200:
            breaches = r.json()
            table = Table(title=f"🔓 Data Breaches ({len(breaches)} found)", border_style="red")
            table.add_column("Site", style="cyan", width=20)
            table.add_column("Date", style="yellow", width=12)
            table.add_column("Data Leaked", style="red")
            for b in breaches:
                table.add_row(b["Name"], b["BreachDate"], ", ".join(b["DataClasses"][:4]))
            console.print(table)
        elif r.status_code == 404:
            console.print("[bold green]✅ Not found in any known data breaches.[/]")
        elif r.status_code == 401:
            # Try alternative free breach check
            alt_breach_check(email)
    except Exception as e:
        alt_breach_check(email)

def alt_breach_check(email):
    """Alternative: breach.sh or leakcheck free tier"""
    try:
        r = requests.get(
            f"https://leakcheck.io/api/public?check={email}",
            timeout=6, headers={"User-Agent": "Mozilla/5.0"}
        )
        if r.status_code == 200:
            data = r.json()
            if data.get("found", 0) > 0:
                console.print(f"[red]⚠️ Found in {data['found']} breach(es) (leakcheck.io)[/]")
                sources = data.get("sources", [])
                if sources:
                    console.print(f"[yellow]Sources: {', '.join(sources[:5])}[/]")
            else:
                console.print("[green]✅ No breaches found (leakcheck.io)[/]")
    except:
        console.print("[dim]Breach check unavailable (API key required for full results)[/]")

def disposable_check(domain):
    """Check if email domain is disposable/temp"""
    try:
        r = requests.get(
            f"https://disposable.debounce.io/?email=test@{domain}",
            timeout=5
        ).json()
        is_disposable = r.get("disposable", "false")
        if is_disposable == "true":
            console.print(f"[red]🗑️  Disposable/Temporary email domain detected![/]")
        else:
            console.print(f"[green]✅ Domain is not disposable.[/]")
    except:
        pass

def reputation_check(email):
    """Email reputation via emailrep.io (free)"""
    try:
        r = requests.get(
            f"https://emailrep.io/{email}",
            headers={"User-Agent": "GhostTrace-OSINT"},
            timeout=6
        ).json()

        table = Table(title="🔍 Email Reputation", border_style="cyan")
        table.add_column("Property", style="cyan", width=22)
        table.add_column("Value", style="yellow")

        table.add_row("Reputation", r.get("reputation", "N/A").upper())
        table.add_row("Suspicious", "🔴 YES" if r.get("suspicious") else "🟢 No")
        table.add_row("Spam", "🔴 YES" if r.get("details", {}).get("spam") else "🟢 No")
        table.add_row("Blacklisted", "🔴 YES" if r.get("details", {}).get("blacklisted") else "🟢 No")
        table.add_row("Free Provider", "✅ Yes" if r.get("details", {}).get("free_provider") else "No")
        table.add_row("Deliverable", "✅ Yes" if r.get("details", {}).get("deliverable") else "❌ No")
        table.add_row("Valid MX", "✅ Yes" if r.get("details", {}).get("valid_mx") else "❌ No")
        table.add_row("Profiles Found", str(r.get("details", {}).get("profiles", [])))
        table.add_row("Last Seen", r.get("details", {}).get("last_seen", "N/A"))
        table.add_row("Days Since Seen", str(r.get("details", {}).get("days_since_domain_creation", "N/A")))

        console.print(table)
    except Exception as e:
        console.print(f"[dim]Email reputation check failed: {e}[/]")
