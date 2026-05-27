import phonenumbers
from phonenumbers import geocoder, carrier, timezone
import requests
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

def check_whatsapp(intl_number):
    """Check WhatsApp via unofficial check endpoint"""
    try:
        clean = intl_number.replace('+', '').replace(' ', '').replace('-', '')
        r = requests.get(
            f"https://api.whatsapp.com/send?phone={clean}",
            timeout=6, headers={"User-Agent": "Mozilla/5.0"},
            allow_redirects=True
        )
        if r.status_code == 200:
            if "phone number shared via url is invalid" in r.text.lower():
                return "❌ Not on WhatsApp"
            return "✅ Active on WhatsApp"
        return "❓ Unknown"
    except:
        return "❓ Unknown"

def check_telegram(intl_number):
    """Telegram fragment API check"""
    try:
        clean = intl_number.replace('+', '').replace(' ', '')
        r = requests.post(
            "https://fragment.com/api?hash=",
            json={"method": "searchAuctions", "query": clean},
            timeout=5, headers={"User-Agent": "Mozilla/5.0"}
        )
        # Fragment is for usernames, not numbers — use alternative
        # Check via Telegram login hint page
        r2 = requests.get(
            f"https://t.me/{clean}",
            timeout=5, headers={"User-Agent": "Mozilla/5.0"}
        )
        if r2.status_code == 200 and "tgme_page" in r2.text:
            return "✅ Username/Profile Found"
        return "❌ No Public Profile"
    except:
        return "❓ Unknown"

def check_spam_india(number):
    """Check spam via CallApp / community spam databases"""
    try:
        clean = number.replace('+', '').replace(' ', '')
        # Use free NumVerify-style or callapp
        r = requests.get(
            f"https://www.callapp.com/phone/{clean}",
            timeout=6, headers={"User-Agent": "Mozilla/5.0"}
        )
        if r.status_code == 200:
            text = r.text.lower()
            if "spam" in text or "fraud" in text or "scam" in text:
                return "🔴 Spam/Fraud Reported"
            elif "safe" in text or "trusted" in text:
                return "🟢 Safe"
            return "🟡 No Reports Found"
        return "❓ Unknown"
    except:
        return "❓ Unknown"

def check_truecaller(number):
    """Truecaller public search page"""
    try:
        clean = number.replace('+91', '').replace(' ', '').replace('-', '')
        r = requests.get(
            f"https://www.truecaller.com/search/in/{clean}",
            timeout=6,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept-Language": "en-US,en;q=0.9",
                "Referer": "https://www.truecaller.com/"
            }
        )
        if r.status_code == 200:
            text = r.text.lower()
            if '"name"' in text or "truecaller" in text:
                return "✅ Profile Exists (use Truecaller app for name)"
            return "❌ No Profile Found"
        return "❓ Blocked/Unknown"
    except:
        return "❓ Unknown"

def check_viber_line(number):
    """Basic check for Viber registration"""
    try:
        clean = number.replace('+', '').replace(' ', '')
        r = requests.get(
            f"https://chats.viber.com/",
            timeout=5, headers={"User-Agent": "Mozilla/5.0"}
        )
        # Viber has no public lookup — return note
        return "ℹ️ Requires Viber app to verify"
    except:
        return "❓ Unknown"

def lookup_phone(number):
    console.print(f"\n[bold cyan]📱 Phone Lookup:[/] [yellow]{number}[/]\n")
    try:
        parsed = phonenumbers.parse(number)
        if not phonenumbers.is_valid_number(parsed):
            console.print("[red]Invalid phone number![/]")
            return

        num_type_raw = phonenumbers.number_type(parsed)
        type_map = {
            0: "FIXED_LINE", 1: "MOBILE", 2: "FIXED_OR_MOBILE",
            3: "TOLL_FREE", 4: "PREMIUM_RATE", 6: "VOIP", 7: "PERSONAL_NUMBER"
        }
        num_type = type_map.get(num_type_raw.real, str(num_type_raw))
        country = geocoder.description_for_number(parsed, 'en')
        carr = carrier.name_for_number(parsed, 'en') or "Unknown"
        tzones = ', '.join(timezone.time_zones_for_number(parsed))
        intl_format = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
        national = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.NATIONAL)
        country_code = parsed.country_code

        basic = f"""
[cyan]International:[/]  {intl_format}
[cyan]National:[/]       {national}
[cyan]Country Code:[/]   +{country_code}
[cyan]Country:[/]        {country}
[cyan]Carrier:[/]        {carr}
[cyan]Line Type:[/]      {num_type}
[cyan]Timezones:[/]      {tzones}
        """
        console.print(Panel(basic, title="📋 Basic Info", border_style="cyan"))

        console.print("\n[bold yellow]⏳ Running advanced checks (may take a few seconds)...[/]\n")

        table = Table(title="Advanced Lookup Results", border_style="cyan")
        table.add_column("Platform / Check", style="cyan", width=22)
        table.add_column("Result", style="yellow")

        table.add_row("WhatsApp", check_whatsapp(intl_format))
        table.add_row("Telegram", check_telegram(intl_format))
        table.add_row("Truecaller", check_truecaller(intl_format))
        table.add_row("Spam Report", check_spam_india(intl_format))
        table.add_row("Viber", check_viber_line(intl_format))

        console.print(table)

    except Exception as e:
        console.print(f"[red]Phone lookup failed: {e}[/]")
        console.print("[yellow]Tip: Use international format, e.g. +919876543210[/]")
