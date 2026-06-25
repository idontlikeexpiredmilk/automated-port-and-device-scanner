import socket
import subprocess
import os
import sys
from concurrent.futures import ThreadPoolExecutor

# Define network and ports that target
# Adjusted to end with a dot so the loop can correctly add numbers 1-254
BASE_IP = "192.111.1"
COMMON_PORTS = [21, 22, 23, 25, 80, 139, 443, 445, 3389, 8080]

def ping_device(ip):
    """pings IP address to see if devices on the network are online"""
    # determines ping flag based on the OS users are using
    param = "-n" if sys.platform.lower() == "win32" else "-c"
    command = ["ping", param, "1", "-w", "500", ip]
    
    # runs ping command and makes it silent/undetected
    response = subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    if response.returncode == 0:
        return ip
    return None

def scan_single_port(ip, port):
    """checks the list of ports on device to check if open"""
    try:
        # creates a tcp socket connection
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.3)
            result = s.connect_ex((ip, port))
            if result == 0:
                return port
    except Exception:
        pass
    return None

def audit_device_ports(ip):
    """scans all common ports on a active device using threads"""
    open_ports = []
    # recommended amount of threads is 10 so it can be quick
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(scan_single_port, ip, port) for port in COMMON_PORTS]
        for future in futures:
            port = future.result()
            if port:
                open_ports.append(port)
    return open_ports

def run_network_audit():
    print(f"[*] starting network audit on subnet: {BASE_IP}1 to {BASE_IP}255")
    print(f"[*] checking for open ports: {COMMON_PORTS}\n" + "-"*50)
    
    # FIXED: Corrected the f-string curly braces to properly combine BASE_IP and i
    ip_list = [f"{BASE_IP}{i}" for i in range(1, 255)]
    active_devices = []
    
    print("[*] 1: scanning for active devices on local network.")
    with ThreadPoolExecutor(max_workers=50) as executor:
        results = executor.map(ping_device, ip_list)
        for ip in results:
            if ip:
                active_devices.append(ip)
                print(f"   [+] device found online: {ip}")
                
    print(f"\n[*] auditing ports on {len(active_devices)} active devices.")
    print("-"*50)
    
    # for every device found look for open ports
    for device_ip in active_devices:
        print(f"Scanning ports for {device_ip}")
        open_ports = audit_device_ports(device_ip)
        
        if open_ports:
            for port in open_ports:
                print(f"   port {port} is open")
        else:
            print("   No common ports are open :/ aw dangit")
        print("-"*50)

if __name__ == "__main__":
    run_network_audit()
