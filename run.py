"""
run.py — ScriptDrop local development entry point.
Prints localhost, LAN IP, and public IP. Refuses to start if DEBUG=True in production.
"""
import os, socket, sys
import httpx, uvicorn


def get_lan_ip() -> str:
    try: return socket.gethostbyname(socket.gethostname())
    except: return "unavailable"


def get_public_ip() -> str:
    try: return httpx.get("https://api.ipify.org", timeout=5).text.strip()
    except: return "unavailable"


def main():
    debug = os.getenv("DEBUG", "False").lower()
    if os.getenv("VERCEL") and debug == "true":
        print("ERROR: DEBUG=True is not allowed in production. Set DEBUG=False.")
        sys.exit(1)
    print("=" * 52)
    print("  ScriptDrop — dev server")
    print(f"  Local  : http://localhost:8000")
    print(f"  LAN    : http://{get_lan_ip()}:8000")
    print(f"  Public : http://{get_public_ip()}:8000")
    print("=" * 52)
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=(debug == "true"))


if __name__ == "__main__":
    main()
