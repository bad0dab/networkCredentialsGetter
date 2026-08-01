import subprocess
import sys
import ctypes
import os
import re
import tempfile
import xml.etree.ElementTree as ET

def is_admin():
    """Checks if the script is running with elevated (Administrator) privileges."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False

def request_admin_privileges():
    """Relaunches the script inside an elevated Command Prompt."""
    try:
        script_path = os.path.abspath(sys.argv[0])

        # Build the command that cmd.exe will execute
        command = f'python "{script_path}"'
        if len(sys.argv) > 1:
            command += " " + " ".join(f'"{arg}"' for arg in sys.argv[1:])

        result = ctypes.windll.shell32.ShellExecuteW(
            None, "runas", "cmd.exe", f'/k {command}', None, 1
        )

        if result <= 32:
            print(f"[!] Error: ShellExecuteW failed with system error code {result}")
            return False
        return True
    except Exception as e:
        print(f"[!] Error requesting admin privileges: {e}")
        return False

def get_current_ssid():
    """
    Extracts the SSID of the currently connected Wi-Fi network.
    Uses regex to isolate the SSID line, ignoring BSSID to avoid MAC address confusion.
    Note: If Location Services are globally disabled via GPO, Windows may blank this output
    even for Administrators to prevent Wi-Fi based geolocation tracking.
    """
    try:
        result = subprocess.run(
            ["netsh", "wlan", "show", "interfaces"],
            capture_output=True,
            text=True,
            check=False,
            errors='ignore'
        )

        # Regex looks for " SSID : <Name>" while inherently ignoring "BSSID"
        for line in result.stdout.splitlines():
            match = re.match(r"^\s*SSID\s*:\s*(.+)$", line, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
    except Exception as e:
        print(f"[!] Error retrieving current SSID: {e}")
        return None

def get_wifi_password(ssid):
    """
    Retrieves the plaintext Wi-Fi password for a given profile.
    Optimized: Exports the profile to a temporary XML file to bypass all 
    OS language localization issues (e.g., bypassing "Contenuto chiave").
    """
    try:
        # Create a secure temporary directory that automatically cleans itself up
        with tempfile.TemporaryDirectory() as temp_dir:
            cmd = [
                "netsh", "wlan", "export", "profile", 
                f"name={ssid}", f"folder={temp_dir}", "key=clear"
            ]
            
            # Execute the export command silently
            export_result = subprocess.run(
                cmd, capture_output=True, text=True, check=False, errors='ignore'
            )
            
            if export_result.returncode != 0:
                return None

            # Locate the generated XML file (format is usually Wi-Fi-<SSID>.xml)
            for file_name in os.listdir(temp_dir):
                if file_name.endswith(".xml"):
                    file_path = os.path.join(temp_dir, file_name)
                    
                    # Parse the XML tree
                    tree = ET.parse(file_path)
                    root = tree.getroot()
                    
                    # Microsoft's WLAN XML namespace
                    ns = {'ns': 'http://www.microsoft.com/networking/WLAN/profile/v1'}
                    
                    # Search specifically for the keyMaterial node
                    key_material = root.find('.//ns:keyMaterial', ns)
                    
                    if key_material is not None and key_material.text:
                        return key_material.text
        return None
    except Exception as e:
        print(f"[!] Error extracting password from XML profile: {e}")
        return None

def main():
    if sys.platform != "win32":
        print("[!] This specific payload is intended for Windows systems only.")
        return 1

    # Privilege escalation check
    if not is_admin():
        print("[*] Insufficient privileges. Requesting Administrator access...")
        success = request_admin_privileges()
        sys.exit(0 if success else 1)

    print("[*] Execution context: SYSTEM/Administrator.")
    print("=" * 40)
    
    current_ssid = get_current_ssid()

    if not current_ssid:
        print("[!] Target SSID could not be retrieved.")
        print("[-] Mitigation: Verify the device is connected to a network and Location Services are active.")
        input("\nPress Enter to exit...")
        return 1

    print(f"[*] Active interface connected to: {current_ssid}")

    password = get_wifi_password(current_ssid)
    
    if password:
        print("\n[+] Credentials Acquired:")
        print("-" * 30)
        print(f"SSID : {current_ssid}")
        print(f"PSK  : {password}")
        print("-" * 30)
    else:
        print("[-] Could not retrieve password. The network may be OPEN (no security) or uses WPA2/3-Enterprise.")

    input("\nPress Enter to exit...")
    return 0

if __name__ == "__main__":
    sys.exit(main())