import sys
from rich.console import Console
from rich.panel import Panel
from modules.username import search_username
from modules.ip_lookup import lookup_ip
from modules.email_lookup import lookup_email
from modules.dns_whois import dns_lookup, whois_lookup
from modules.phone_lookup import lookup_phone

console = Console()

BANNER = """
[bold red]
  ██████  ██░ ██  ▒█████    ██████ ▄▄▄█████▓ ██▀███   ▄▄▄       ▄████▄  ▓█████
▒██    ▒ ▓██░ ██▒▒██▒  ██▒▒██    ▒ ▓  ██▒ ▓▒▓██ ▒ ██▒▒████▄    ▒██▀ ▀█  ▓█   ▀
░ ▓██▄   ▒██▀▀██░▒██░  ██▒░ ▓██▄   ▒ ▓██░ ▒░▓██ ░▄█ ▒▒██  ▀█▄  ▒▓█    ▄ ▒███
  ▒   ██▒░▓█ ░██ ▒██   ██░  ▒   ██▒░ ▓██▓ ░ ▒██▀▀█▄  ░██▄▄▄▄██ ▒▓▓▄ ▄██▒▒▓█  ▄
▒██████▒▒░▓█▒░██▓░ ████▓▒░▒██████▒▒  ▒██▒ ░ ░██▓ ▒██▒ ▓█   ▓██▒▒ ▓███▀ ░░▒████▒
▒ ▒▓▒ ▒ ░ ▒ ░░▒░▒░ ▒░▒░▒░ ▒ ▒▓▒ ▒ ░  ▒ ░░   ░ ▒▓ ░▒▓░ ▒▒   ▓▒█░░ ░▒ ▒  ░░░ ▒░ ░
░ ░▒  ░ ░ ▒ ░▒░ ░  ░ ▒ ▒░ ░ ░▒  ░ ░    ░      ░▒ ░ ▒░  ▒   ▒▒ ░  ░  ▒    ░ ░  ░
░  ░  ░   ░  ░░ ░░ ░ ░ ▒  ░  ░  ░    ░        ░░   ░   ░   ▒   ░           ░
      ░   ░  ░  ░    ░ ░        ░              ░           ░  ░░ ░         ░  ░
[/bold red]
[bold white]          OSINT Framework Tool | By: YOU | Educational Use Only[/bold white]
"""

def menu():
    console.print(BANNER)
    console.print(Panel(
        "[1] Username Search\n[2] IP Lookup\n[3] Email Lookup\n[4] DNS Lookup\n[5] WHOIS Lookup\n[6] Phone Lookup\n[0] Exit",
        title="[bold cyan]Select Module[/]",
        border_style="cyan"
    ))

def main():
    while True:
        menu()
        choice = input("\n  Select > ").strip()

        if choice == "1":
            username = input("  Enter username: ").strip()
            search_username(username)
        elif choice == "2":
            ip = input("  Enter IP address: ").strip()
            lookup_ip(ip)
        elif choice == "3":
            email = input("  Enter email: ").strip()
            lookup_email(email)
        elif choice == "4":
            domain = input("  Enter domain (e.g. google.com): ").strip()
            dns_lookup(domain)
        elif choice == "5":
            domain = input("  Enter domain (e.g. google.com): ").strip()
            whois_lookup(domain)
        elif choice == "6":
            number = input("  Enter phone number (e.g. +919876543210): ").strip()
            lookup_phone(number)
        elif choice == "0":
            console.print("\n[bold red]Goodbye! 👋[/]\n")
            sys.exit()
        else:
            console.print("[red]Invalid choice![/]")

if __name__ == "__main__":
    main()
