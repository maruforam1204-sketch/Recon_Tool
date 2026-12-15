import os
import re
import csv
import time
import dns.resolver
import requests
from urllib.parse import urlsplit

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WORDLIST_DIR = os.path.join(BASE_DIR, "wordlists")
RESULTS_DIR = os.path.join(BASE_DIR, "results")

SUBDOMAIN_FILE = os.path.join(WORDLIST_DIR, "subdomains.txt")
ENDPOINT_FILE = os.path.join(WORDLIST_DIR, "endpoints.txt")

os.makedirs(RESULTS_DIR, exist_ok=True)

DOMAIN_PATTERN = (
    r"^(?=.{1,253}$)"
    r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+"
    r"[a-z]{2,63}$"
)


def load_wordlist(path):
    """Load non-empty, non-comment lines from a wordlist."""
    with open(path, "r", encoding="utf-8") as file:
        return [
            line.strip()
            for line in file
            if line.strip() and not line.strip().startswith("#")
        ]


def discover_subdomains(target):
    print("\n========== SUBDOMAIN DISCOVERY ==========")
    results = []

    try:
        words = load_wordlist(SUBDOMAIN_FILE)
    except FileNotFoundError:
        print("[!] Missing wordlist:", SUBDOMAIN_FILE)
        return results

    resolver = dns.resolver.Resolver()
    resolver.timeout = 2
    resolver.lifetime = 3

    for word in words:
        hostname = f"{word}.{target}"

        try:
            answers = resolver.resolve(hostname, "A")
            for answer in answers:
                ip = str(answer)
                print(f"[FOUND] {hostname} -> {ip}")
                results.append([hostname, ip])
        except dns.resolver.NXDOMAIN:
            print(f"[NOT FOUND] {hostname}")
        except dns.resolver.NoAnswer:
            print(f"[NO A RECORD] {hostname}")
        except dns.exception.DNSException as error:
            print(f"[DNS ERROR] {hostname}: {type(error).__name__}")

        time.sleep(0.1)

    output_path = os.path.join(RESULTS_DIR, "subdomains.csv")
    with open(output_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Subdomain", "IPv4 Address"])
        writer.writerows(results)

    print(f"\n[+] Resolved subdomains: {len(results)}")
    print(f"[+] Saved: {output_path}")
    return results


def discover_endpoints(base_url):
    print("\n========== ENDPOINT DISCOVERY ==========")
    results = []

    try:
        endpoints = load_wordlist(ENDPOINT_FILE)
    except FileNotFoundError:
        print("[!] Missing wordlist:", ENDPOINT_FILE)
        return results

    session = requests.Session()
    session.headers.update({"User-Agent": "ReconTool/1.0 (authorized testing)"})

    for endpoint in endpoints:
        path = endpoint.lstrip("/")
        url = f"{base_url}/{path}"

        try:
            response = session.get(
                url,
                timeout=5,
                allow_redirects=False,
                stream=True,
            )
            status = response.status_code
            print(f"[CHECKED] {url} -> {status}")
            results.append([url, status, response.headers.get("Location", "")])
            response.close()
        except requests.RequestException as error:
            error_type = type(error).__name__
            print(f"[REQUEST ERROR] {url} -> {error_type}")
            results.append([url, "ERROR", error_type])

        time.sleep(0.5)

    output_path = os.path.join(RESULTS_DIR, "endpoints.csv")
    with open(output_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["URL", "HTTP Status", "Redirect Location / Error"])
        writer.writerows(results)

    print(f"\n[+] Endpoints checked: {len(results)}")
    print(f"[+] Saved: {output_path}")
    return results


def main():
    print("=" * 50)
    print("              RECONTOOL v1.1")
    print("  Subdomain & Endpoint Discovery Tool")
    print("=" * 50)
    print("Use only domains you own or are explicitly authorized to test.")

    target_input = input(
        "\nEnter target domain or URL (example: https://example.com): "
    ).strip()

    if not target_input:
        print("[!] No target entered. Exiting.")
        return

    # If the user enters only a hostname, use HTTPS by default.
    if "://" not in target_input:
        target_input = "https://" + target_input

    try:
        parsed = urlsplit(target_input)
        scheme = parsed.scheme.lower()
        hostname = (parsed.hostname or "").lower()
        port = parsed.port  # Also validates that the port is numeric and in range.
    except ValueError:
        print("[!] Invalid URL or port.")
        return

    if scheme not in ("http", "https"):
        print("[!] Only HTTP and HTTPS URLs are supported.")
        return

    # Accept a hostname or a base URL only; do not silently ignore paths,
    # query strings, fragments, or embedded credentials.
    if (
        not hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.path not in ("", "/")
        or parsed.query
        or parsed.fragment
        or not re.fullmatch(DOMAIN_PATTERN, hostname)
    ):
        print("[!] Invalid target. Enter a valid domain or base URL only.")
        print("    Examples: example.in, https://example.com, http://example.org")
        return

    target = hostname
    netloc = hostname if port is None else f"{hostname}:{port}"
    base_url = f"{scheme}://{netloc}"

    confirmation = input(
        f"\nConfirm you have permission to test {base_url} (yes/no): "
    ).strip().lower()

    if confirmation != "yes":
        print("[!] Permission not confirmed. Exiting.")
        return

    print(f"\n[+] Target: {base_url}")
    subdomain_results = discover_subdomains(target)
    endpoint_results = discover_endpoints(base_url)

    print("\n" + "=" * 50)
    print("                  SCAN SUMMARY")
    print("=" * 50)
    print(f"Target: {base_url}")
    print(f"Resolved subdomain records: {len(subdomain_results)}")
    print(f"Endpoints checked: {len(endpoint_results)}")
    print(f"Reports folder: {RESULTS_DIR}")
    print("\n[+] ReconTool finished.")


if __name__ == "__main__":
    main()



