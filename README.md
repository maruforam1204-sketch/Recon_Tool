# ReconTool v1.0

A beginner-friendly Python reconnaissance practice project for **authorized** subdomain and endpoint discovery.

## Features
- Checks candidate subdomains from a text wordlist using DNS A-record lookups.
- Resolves discovered names to IPv4 addresses.
- Checks common HTTPS paths from a text wordlist.
- Records HTTP status codes and redirect locations.
- Exports results to CSV files.

## Requirements
- Python 3.9+
- Internet connection
- Permission to test the target domain

## Setup

### Windows (PowerShell)
```powershell
cd ReconTool
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py main.py
```

If PowerShell blocks activation, you can install and run without activating:
```powershell
py -m pip install -r requirements.txt
py main.py
```

### Linux / macOS
```bash
cd ReconTool
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

## Usage
1. Run the program.
2. Enter a domain name only, such as `example.com` (no scheme or path).
3. Confirm that you own the domain or have explicit authorization to test it.
4. Review the reports in the `results/` directory.

## Output
- `results/subdomains.csv`
- `results/endpoints.csv`

The `results/` directory is included in the project; CSV files are generated after a run.

## Important limitations
- This is a learning tool, not a complete VAPT scanner.
- Subdomain discovery is wordlist-based; it does not find every subdomain.
- The DNS module currently checks A records only.
- Endpoint checks use HTTPS and do not automatically switch to HTTP.
- HTTP status codes do not establish that a resource is vulnerable.
- A 401 or 403 may indicate a restricted resource, not a security weakness.
- Requests are deliberately paced. Do not increase scan speed or use against systems without permission.

  Run Tool :
  <img width="1919" height="476" alt="image" src="https://github.com/user-attachments/assets/9125d05a-d858-4c45-bcd1-adeee57a5e34" />

  <img width="1291" height="653" alt="image" src="https://github.com/user-attachments/assets/b9d915d0-ed5d-4952-bd7c-82a1707ff795" />

  <img width="1027" height="671" alt="image" src="https://github.com/user-attachments/assets/b47b7418-f6a5-4242-a8fa-1646c497fbb3" />



