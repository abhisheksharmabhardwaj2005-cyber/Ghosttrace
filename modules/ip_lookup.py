import requests
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

def lookup_ip(ip):
    console.print(f"\n[bold cyan]🌐 IP Lookup:[/] [yellow]{ip}[/]\n")

    # Primary: ip-api.com (free, detailed)
    try:
        r = requests.get(
            f"http://ip-api.com/json/{ip}?fields=status,message,country,countryCode,region,regionName,city,zip,lat,lon,timezone,isp,org,as,asname,reverse,mobile,proxy,hosting,query",
            timeout=6
        ).json()

        if r.get("status") == "fail":
            console.print(f"[red]Lookup failed: {r.get('message')}[/]")
            return

        # Abuse check via AbuseIPDB (no key needed for basic)
        abuse_info = check_abuse(ip)

        # Shodan basic check
        shodan_info = check_shodan(ip)

        basic = f"""
[cyan]IP Address:[/]     {r.get('query')}
[cyan]Country:[/]        {r.get('country')} ({r.get('countryCode')})
[cyan]Region:[/]         {r.get('regionName')} ({r.get('region')})
[cyan]City:[/]           {r.get('city')}
[cyan]ZIP:[/]            {r.get('zip') or 'N/A'}
[cyan]Coordinates:[/]    {r.get('lat')}, {r.get('lon')}
[cyan]Timezone:[/]       {r.get('timezone')}
[cyan]ISP:[/]            {r.get('isp')}
[cyan]Organization:[/]   {r.get('org')}
[cyan]AS:[/]             {r.get('as')}
[cyan]AS Name:[/]        {r.get('asname')}
[cyan]Reverse DNS:[/]    {r.get('reverse') or 'N/A'}
        """
        console.print(Panel(basic, title="📋 IP Information", border_style="cyan"))

        # Flags table
        flags = Table(title="🚩 Risk Flags", border_style="yellow")
        flags.add_column("Flag", style="cyan", width=20)
        flags.add_column("Value", style="yellow")

        mobile = "✅ Yes" if r.get('mobile') else "❌ No"
        proxy  = "🔴 YES (VPN/Proxy)" if r.get('proxy') else "🟢 No"
        hosting= "⚠️ Yes (Datacenter)" if r.get('hosting') else "🟢 No"

        flags.add_row("Mobile Network", mobile)
        flags.add_row("Proxy/VPN/Tor", proxy)
        flags.add_row("Hosting/DC", hosting)
        flags.add_row("Abuse Reports", abuse_info)
        flags.add_row("Open Ports", shodan_info)

        console.print(flags)

        # Google Maps link
        console.print(f"\n[dim]🗺  Maps: https://maps.google.com/?q={r.get('lat')},{r.get('lon')}[/]\n")

    except Exception as e:
        console.print(f"[red]IP lookup failed: {e}[/]")

def check_abuse(ip):
    """AbuseIPDB public check"""
    try:
        r = requests.get(
            f"https://api.abuseipdb.com/api/v2/check",
            headers={"Key": "", "Accept": "application/json"},
            params={"ipAddress": ip, "maxAgeInDays": 90},
            timeout=5
        )
        if r.status_code == 200:
            data = r.json().get("data", {})
            score = data.get("abuseConfidenceScore", 0)
            reports = data.get("totalReports", 0)
            if score > 50:
                return f"🔴 Score: {score}% ({reports} reports)"
            elif score > 0:
                return f"🟡 Score: {score}% ({reports} reports)"
            return "🟢 Clean (0 reports)"
        elif r.status_code == 401:
            return "ℹ️ API key needed for full check"
    except:
        pass
    return "❓ Unknown"

def check_shodan(ip):
    """Shodan InternetDB - FREE, no key needed"""
    try:
        r = requests.get(f"https://internetdb.shodan.io/{ip}", timeout=5).json()
        ports = r.get("ports", [])
        vulns = r.get("vulns", [])
        tags  = r.get("tags", [])
        if not ports and not vulns:
            return "🟢 No open ports found"
        result = ""
        if ports:
            result += f"Ports: {', '.join(map(str, ports))}"
        if vulns:
            result += f" | CVEs: {', '.join(vulns[:3])}"
        if tags:
            result += f" | Tags: {', '.join(tags)}"
        return f"⚠️ {result}"
    except:
        return "❓ Unknown"
