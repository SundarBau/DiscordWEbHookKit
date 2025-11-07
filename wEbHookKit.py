import requests
import re
import sys
import time

try:
    import pyfiglet
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyfiglet"])
    import pyfiglet

WEBHOOK_RE = re.compile(
    r"^https://(?:(?:canary|ptb)\.)?(?:discord(?:app)?\.com)/api/webhooks/\d+/.+",
    re.IGNORECASE,
)

# -------------------------
#  Functions
# -------------------------
def print_banner():
    banner = pyfiglet.figlet_format("BALE GREAT", font="slant")
    print(banner)
    print("Discord Webhook by BALE")
    print("-" * 50)

def get_webhook_url():
    """
    Safely retrieves a Discord webhook URL from input, auto-cleans pasted links.
    """
    url = input("Paste the Discord webhook URL: ").strip()
    url = url.replace("\n", "").replace("\r", "")  
    url = url.replace("<", "").replace(">", "")    
    if not url:
        print("No URL entered. Exiting.")
        sys.exit(1)
    if not WEBHOOK_RE.match(url):
        print("The URL doesn't look like a valid Discord webhook. Check and try again.")
        sys.exit(1)
    return url

def send_webhook(webhook_url, message):
    payload = {"content": message}
    try:
        resp = requests.post(webhook_url, json=payload, timeout=10)
        return resp.status_code in (200, 204), (resp.status_code, resp.text)
    except requests.RequestException as e:
        print(f"Network error: {e}")
        return False, None

def delete_webhook(webhook_url):
    try:
        confirm = input("Are you sure you want to DELETE this webhook? (yes/no): ").lower().strip()
        if confirm != "yes":
            print("Deletion canceled.")
            return
        resp = requests.delete(webhook_url, timeout=10)
        if resp.status_code in (200, 204):
            print("✅ Webhook deleted successfully.")
        elif resp.status_code == 404:
            print("❌ Webhook not found. It may already be deleted.")
        else:
            print(f"❌ Failed to delete webhook. Status: {resp.status_code} | {resp.text}")
    except requests.RequestException as e:
        print(f"Network error: {e}")

def check_webhook(webhook_url):
    """Fetches webhook info (works for standard valid webhooks)"""
    try:
        resp = requests.get(webhook_url, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            print("\n📋 Webhook Info:")
            print(f"Name       : {data.get('name')}")
            print(f"Channel ID : {data.get('channel_id')}")
            print(f"Guild ID   : {data.get('guild_id')}")
            avatar = data.get('avatar')
            print(f"Avatar URL : {f'https://cdn.discordapp.com/avatars/{data.get('id')}/{avatar}.png' if avatar else 'None'}")
        elif resp.status_code == 404:
            print("❌ Webhook not found. Make sure the URL is correct.")
        elif resp.status_code == 401:
            print("❌ Unauthorized. This webhook may be restricted or deleted.")
        else:
            print(f"❌ Failed to fetch webhook info. Status: {resp.status_code}")
    except requests.RequestException as e:
        print(f"Network error: {e}")

def send_multiple_messages(webhook_url):
    msg = input("Enter the message to send: ").strip()
    if not msg:
        print("Empty message. Exiting.")
        return
    try:
        count = int(input("How many times do you want to send it? (1–100): ").strip())
        if not (1 <= count <= 100):
            print("Please enter a number between 1 and 100.")
            return
    except ValueError:
        print("Invalid number.")
        return

    for i in range(count):
        ok, err = send_webhook(webhook_url, msg)
        if ok:
            print(f"[{i+1}/{count}] Message sent successfully!")
        else:
            print(f"[{i+1}/{count}] Failed to send message. {err}")
        time.sleep(0.5)

# -------------------------
# Main Program
# -------------------------
def main():
    print_banner()
    print("[1] Send messages")
    print("[2] Delete webhook")
    print("[3] Check webhook info")
    print("[4] Exit")

    choice = input("Select an option (1–4): ").strip()

    if choice == "4":
        print("Goodbye!")
        sys.exit(0)

    url = get_webhook_url()

    if choice == "1":
        send_multiple_messages(url)
    elif choice == "2":
        delete_webhook(url)
    elif choice == "3":
        check_webhook(url)
    else:
        print("Invalid option. Exiting.")

if __name__ == "__main__":
    main()
