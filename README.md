# AsyncScanner - Ultra-Fast Asynchronous Port Scanner

A lightweight, zero-dependency, ultra-fast TCP port scanner and service banner grabber written in Python using modern `asyncio`. Designed for security audits, reconnaissance, and showcasing modern network programming capabilities.

## 🚀 Features

*   **Asynchronous Core:** Uses Python's `asyncio` for high-concurrency network polling (up to hundreds of ports scanned simultaneously).
*   **Zero Dependencies:** Only uses the Python Standard Library. No need to install `pip` packages.
*   **Banner Grabbing:** Automatically attempts to capture service banners (e.g., SSH, FTP version headers) from open ports.
*   **Service Name Resolution:** Maps open ports to their standard registered service names using built-in socket APIs.
*   **Structured Reports:** Option to export scan results to a clean, parser-friendly JSON file.
*   **Beautiful Terminal UI:** Styled output with colorized logs and dynamic metrics.

---

## 🛠️ Requirements

*   Python 3.7 or higher.
*   Compatible with Windows, Linux, and macOS.

---

## 💻 How to Use

Clone the repository and run the script:

```bash
# Clone the repository (if downloaded from GitHub)
git clone https://github.com/YOUR_USERNAME/async-port-scanner.git
cd async-port-scanner

# Scan standard ports (1-1024) of a target host
python scanner.py -t scanme.nmap.org

# Scan specific ports
python scanner.py -t 127.0.0.1 -p 22,80,443,8080

# Scan all ports (1-65535) with custom timeout and save to JSON
python scanner.py -t 192.168.1.1 -p 1-65535 --timeout 0.5 -o report.json
```

### Command Line Arguments

| Argument | Long Flag | Description | Default |
| :--- | :--- | :--- | :--- |
| `-t` | `--target` | **[Required]** Domain name or IP address of the target | None |
| `-p` | `--ports` | Port range (e.g., `80`, `22,80,443`, or `1-1024`) | `1-1024` |
| `--timeout` | `--timeout` | Maximum wait time per connection in seconds | `1.0` |
| `--concurrency` | `--concurrency` | Maximum number of concurrent connections | `200` |
| `-o` | `--output` | Save scan results as a JSON report | None |

---

## 📸 Example Output

```text
   ___                               _____                                 
  / _ | ___ __ __ ___  ____ ___     / ___/ ____ ___ _ ___   ___  ___  ____ 
 / __ |(_-</ // // _ \/ __// _ \   /__  / / __// _ `// _ \ / _ \/ -_)/ __/ 
/_/ |_/___/\_, //_//_/\__/ \___/  /____/  \__/ \_,_//_//_//_//_/\__//_/    
          /___/                                                            
>> An Ultra-Fast Asynchronous Port Scanner & Banner Grabber
>> Written in Python (asyncio) | Zero Dependencies

[*] Target Host: scanme.nmap.org (45.33.32.156)
[*] Scanning 1024 ports with concurrency=200 and timeout=1.0s...
[*] Scan started at: 2026-06-22 13:30:00

  [+] Port 22    - OPEN (ssh) | Banner: SSH-2.0-OpenSSH_6.6.1p1 Ubuntu-2ubuntu2.13
  [+] Port 80    - OPEN (http)
  [+] Port 9929  - OPEN (nping-echo)

[*] Scan completed in: 5.23 seconds
[*] Total open ports found: 3
```

---

## 🔒 Disclaimer

This tool is created for educational purposes and authorized penetration testing only. Do not use it against targets without explicit authorization. The author is not responsible for any misuse or damage caused by this software.
