import subprocess
import sys
import ctypes
import os

def is_admin():
    """Checks if the script is running with admin privileges."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False

def request_admin_privileges():
    """Relaunches the script inside an elevated Command Prompt."""
    try:
        script_path = os.path.abspath(sys.argv[0])

        #build the command that cmd.exe will execute
        command = f'python "{script_path}"'
        if len(sys.argv) > 1:
            command += " " + " ".join(f'"{arg}"' for arg in sys.argv[1:])

        result = ctypes.windll.shell32.ShellExecuteW(
            None,
            "runas",
            "cmd.exe",
            f'/k {command}',
            None,
            1
        )

        if result <= 32:
            print(f"Error: ShellExecuteW failed with code {result}")
            return False

        return True

    except Exception as e:
        print(f"Error requesting admin privileges: {e}")
        return False

def get_current_ssid():
    """Extract the SSID of the currently connected Wi-Fi network."""
    try:
        result = subprocess.run(
            ["netsh", "wlan", "show", "interfaces"],
            capture_output=True,
            text=True,
            check=False,
            encoding='utf-8',
            errors='backslashreplace'
        )
        

        for line in result.stdout.splitlines():
            #ensure we match SSID but not BSSID
            if line.strip().startswith("SSID"):
                parts = line.split(":", 1)
                if len(parts) > 1:
                    return parts[1].strip()
        return None
    except Exception:
        return None

def get_wifi_password(ssid):
    """Retrieve the password for a specific Wi-Fi profile."""
    try:
        cmd = ["netsh", "wlan", "show", "profile", f"name={ssid}", "key=clear"]
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=False,
            encoding='utf-8',
            errors='backslashreplace'
        )
        if result.returncode != 0:
            return None

        for line in result.stdout.splitlines():
            if "Contenuto chiave" in line: #since my pc is in italian i am using the italian words given by the netsh cmd
                parts = line.split(":", 1) #must work on some other way to retrieve the password ONLY
                if len(parts) > 1:
                    return parts[1].strip()
        return None
    except Exception as e:
        print(f"Error retrieving password: {e}")
        return None



def main():
    if sys.platform != "win32":
        print("This script is intended for Windows systems only.")
        return 1

    #check for admin rights
    if not is_admin():
        print("Requesting administrator privileges...")
        success = request_admin_privileges()
        if success:
            print("Admin request sent. The new window will handle the task.")
        else:
            print("Failed to request admin privileges. Please run this script as Administrator manually.")
        sys.exit(0 if success else 1)

    print("Running with Administrator privileges.")
    
    current_ssid = get_current_ssid()

    if not current_ssid:
        print("SSID could not be retrieved")
        return 1

    print(f"Successfully connected to Wi-Fi network: {current_ssid}")

    password = get_wifi_password(current_ssid)
    
    if password:
        print("-" * 30)
        print(f"Network : {current_ssid}")
        print(f"Password: {password}")
        print("-" * 30)
    else:
        print("Could not retrieve password.")

    input("\nPress Enter to exit...")
    return 0

if __name__ == "__main__":
    sys.exit(main())   


    #location services must be enabled for this to work
    #start ms-settings:privacy-location
    #finding a way to bypass this requirement
    #maybe by avoiding it by just using "netsh wlan show profiles"
    #or by using alternative APIs (such as the Native WLAN API via ctypes or pywin32)