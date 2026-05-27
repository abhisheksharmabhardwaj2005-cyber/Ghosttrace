import socket
import requests
import dns.resolver
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

def dns_lookup(domain):
    console.print(f"\n[bold cyan]🌐 DNS Lookup:[/] [yellow]{domain}[/]\n")
    try:
        # Resolve IP
        try:
            ip = socket.gethostbyname(domain)
            console.print(f"[cyan]Resolved IP:[/] [yellow]{ip}[/]\n")
        except:
            pass

        record_types = ['A', 'AAAA', 'MX', 'NS', 'TXT', 'CNAME', 'SOA', 'CAA']
        table = Table(title=f"DNS Records: {domain}", border_style="cyan")
        table.add_column("Type", style="cyan", width=8)
        table.add_column("TTL", style="dim", width=8)
        table.add_column("Value", style="yellow")

        for rtype in record_types:
            try:
                answers = dns.resolver.resolve(domain, rtype)
                for r in answers:
                    table.add_row(rtype, str(answers.rrset.ttl), str(r))
            except:
                pass

        # Subdomain check
        common_subs = ["www", "mail", "ftp", "admin", "api", "dev", "staging", "vpn", "remote", "portal"]
        sub_table = Table(title="🔍 Common Subdomains", border_style="yellow")
        sub_table.add_column("Subdomain", style="cyan")
        sub_table.add_column("IP", style="yellow")
        sub_table.add_column("Status", style="green")

        for sub in common_subs:
            try:
                full = f"{sub}.{domain}"
                ip = socket.gethostbyname(full)
                sub_table.add_row(full, ip, "[green]✅ FOUND[/]")
            except:
                sub_table.add_row(f"{sub}.{domain}", "-", "[dim]Not found[/]")

        console.print(table)
        console.print(sub_table)

    except Exception as e:
        console.print(f"[red]DNS lookup failed: {e}[/]")

def whois_lookup(domain):
    console.print(f"\n[bold cyan]🔍 WHOIS Lookup:[/] [yellow]{domain}[/]\n")
    try:
        import whois
        w = whois.whois(domain)

        def fmt(val):
            if isinstance(val, list):
                return ', '.join(str(v) for v in val[:3])
            return str(val) if val else "N/A"

        table = Table(title=f"WHOIS: {domain}", border_style="cyan")
        table.add_column("Field", style="cyan", width=22)
        table.add_column("Value", style="yellow")

        table.add_row("Domain", fmt(w.domain_name))
        table.add_row("Registrar", fmt(w.registrar))
        table.add_row("Registrar URL", fmt(w.registrar_url) if hasattr(w, 'registrar_url') else "N/A")
        table.add_row("Created", fmt(w.creation_date))
        table.add_row("Expires", fmt(w.expiration_date))
        table.add_row("Updated", fmt(w.updated_date))
        table.add_row("Status", fmt(w.status))
        table.add_row("Name Servers", fmt(w.name_servers))
        table.add_row("Emails", fmt(w.emails))
        table.add_row("Org", fmt(w.org) if hasattr(w, 'org') else "N/A")
        table.add_row("Country", fmt(w.country))
        table.add_row("DNSSEC", fmt(w.dnssec) if hasattr(w, 'dnssec') else "N/A")

        console.print(table)

        # Domain age
        try:
            from datetime import datetime
            created = w.creation_date
            if isinstance(created, list):
                created = created[0]
            if created:
                age = (datetime.now() - created).days
                console.print(f"\n[cyan]Domain Age:[/] [yellow]{age} days ({age//365} years, {(age%365)//30} months)[/]")
        except:
            pass

    except Exception as e:
        console.print(f"[red]WHOIS lookup failed: {e}[/]")
