import asyncio
import socket
import argparse
import json
import sys
from datetime import datetime

# ANSI Color Codes for beautiful terminal output
class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    RESET = '\033[0m'
    BOLD = '\033[1m'
    CYAN = '\033[96m'

BANNER = f"""
{Colors.CYAN}{Colors.BOLD}   ___                               _____                                 
  / _ | ___ __ __ ___  ____ ___     / ___/ ____ ___ _ ___   ___  ___  ____ 
 / __ |(_-</ // // _ \/ __// _ \   /__  / / __// _ `// _ \ / _ \/ -_)/ __/ 
/_/ |_/___/\_, //_//_/\__/ \___/  /____/  \__/ \_,_//_//_//_//_/\__//_/    
          /___/                                                            
{Colors.BLUE}>> An Ultra-Fast Asynchronous Port Scanner & Banner Grabber
>> Written in Python (asyncio) | Zero Dependencies
{Colors.RESET}"""

async def grab_banner(reader, writer):
    """
    Attempts to read banner data from an open socket connection.
    """
    try:
        # Some protocols require a trigger to send a banner, but many send it upon connection (like SSH, FTP)
        data = await asyncio.wait_for(reader.read(1024), timeout=1.5)
        return data.decode('utf-8', errors='ignore').strip()
    except Exception:
        return None

async def scan_port(target_ip, port, timeout, results):
    """
    Scans a single port asynchronously and attempts banner grabbing if open.
    """
    try:
        # Create connection reader and writer asynchronously
        conn = asyncio.open_connection(target_ip, port)
        reader, writer = await asyncio.wait_for(conn, timeout=timeout)
        
        # Connection succeeded, port is open
        banner = await grab_banner(reader, writer)
        writer.close()
        try:
            await writer.wait_closed()
        except Exception:
            pass
        
        # Get service name if known
        try:
            service = socket.getservbyport(port, 'tcp')
        except OSError:
            service = "unknown"
            
        results.append({
            "port": port,
            "status": "open",
            "service": service,
            "banner": banner
        })
        
        # Real-time console output
        banner_str = f" | Banner: {banner}" if banner else ""
        print(f"  {Colors.GREEN}[+]{Colors.RESET} Port {Colors.BOLD}{port:<5}{Colors.RESET} - {Colors.GREEN}OPEN{Colors.RESET} ({service}){Colors.BLUE}{banner_str}{Colors.RESET}")
        
    except (asyncio.TimeoutError, ConnectionRefusedError, OSError):
        # Port is closed or filtered
        pass

async def scan_ports(target_ip, ports, timeout, concurrency):
    """
    Coordinates scanning of ports using a semaphore to limit concurrency.
    """
    results = []
    sem = asyncio.Semaphore(concurrency)
    
    async def worker(port):
        async with sem:
            await scan_port(target_ip, port, timeout, results)

    tasks = [worker(port) for port in ports]
    await asyncio.gather(*tasks)
    return results

def resolve_target(target):
    """
    Resolves hostname to IP address.
    """
    try:
        ip = socket.gethostbyname(target)
        return ip
    except socket.gaierror:
        print(f"{Colors.RED}[!] Error: Could not resolve hostname '{target}'{Colors.RESET}")
        sys.exit(1)

def parse_ports(ports_str):
    """
    Parses ports argument (e.g., '80', '80,443', '1-1024').
    """
    ports = []
    if '-' in ports_str:
        try:
            start, end = map(int, ports_str.split('-'))
            ports = list(range(start, end + 1))
        except ValueError:
            print(f"{Colors.RED}[!] Error: Invalid port range format. Use 'start-end' (e.g., 1-1024){Colors.RESET}")
            sys.exit(1)
    elif ',' in ports_str:
        try:
            ports = [int(p.strip()) for p in ports_str.split(',')]
        except ValueError:
            print(f"{Colors.RED}[!] Error: Invalid comma-separated ports list.{Colors.RESET}")
            sys.exit(1)
    else:
        try:
            ports = [int(ports_str)]
        except ValueError:
            print(f"{Colors.RED}[!] Error: Invalid port number.{Colors.RESET}")
            sys.exit(1)
            
    # Filter valid port range
    valid_ports = [p for p in ports if 1 <= p <= 65535]
    if not valid_ports:
        print(f"{Colors.RED}[!] Error: No valid ports specified (must be between 1 and 65535).{Colors.RESET}")
        sys.exit(1)
    return valid_ports

def save_report(file_path, data):
    """
    Saves the scan results as a JSON report.
    """
    try:
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=4)
        print(f"\n{Colors.GREEN}[*] Scan report successfully saved to {Colors.BOLD}{file_path}{Colors.RESET}")
    except Exception as e:
        print(f"\n{Colors.RED}[!] Failed to save report: {e}{Colors.RESET}")

def main():
    print(BANNER)
    
    parser = argparse.ArgumentParser(description="AsyncScanner: Fast Asynchronous Port Scanner")
    parser.add_argument("-t", "--target", required=True, help="Target IP address or Domain Name")
    parser.add_argument("-p", "--ports", default="1-1024", help="Port range (e.g., '1-1024', '80,443', '22')")
    parser.add_argument("--timeout", type=float, default=1.0, help="Connection timeout in seconds (default: 1.0)")
    parser.add_argument("--concurrency", type=int, default=200, help="Maximum concurrent connections (default: 200)")
    parser.add_argument("-o", "--output", help="Save scan results to a JSON file")
    
    args = parser.parse_args()
    
    target_ip = resolve_target(args.target)
    ports = parse_ports(args.ports)
    
    print(f"{Colors.BLUE}[*] Target Host:{Colors.RESET} {args.target} ({target_ip})")
    print(Colors.BLUE + f"[*] Scanning {len(ports)} ports with concurrency={args.concurrency} and timeout={args.timeout}s..." + Colors.RESET)
    print(Colors.YELLOW + "[*] Scan started at: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + Colors.RESET + "\n")
    
    start_time = time_started = datetime.now()
    
    # Run the async scan loop
    if sys.platform == 'win32':
        # Required on Windows to prevent runtime warnings with asyncio
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        
    results = asyncio.run(scan_ports(target_ip, ports, args.timeout, args.concurrency))
    
    duration = datetime.now() - start_time
    print(f"\n{Colors.YELLOW}[*] Scan completed in: {duration.total_seconds():.2f} seconds{Colors.RESET}")
    print(f"{Colors.BLUE}[*] Total open ports found: {Colors.BOLD}{len(results)}{Colors.RESET}")
    
    # Save output if requested
    if args.output:
        report_data = {
            "target": args.target,
            "ip": target_ip,
            "scan_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "duration_seconds": duration.total_seconds(),
            "open_ports": results
        }
        save_report(args.output, report_data)

if __name__ == "__main__":
    main()
