import subprocess
import sys
import os

def is_root():
    """
    Checks if the script is running with root privileges.
    On Linux, an Effective User ID (euid) of 0 means the user is root.
    """
    return os.geteuid() == 0

def request_root_privileges():
    """
    Relaunches the script using sudo to elevate privileges.
    Unlike Windows ShellExecute, sudo operates natively in the current terminal,
    automatically handling the password prompt securely.
    """
    try:
        print("Requesting root privileges via sudo...")
        # Re-execute the current Python executable with the exact same arguments, but prefixed with sudo
        subprocess.check_call(['sudo', sys.executable] + sys.argv)
        return True
    except subprocess.CalledProcessError:
        # This occurs if the user denies the sudo prompt or types the wrong password
        return False
    except Exception as e:
        print(f"Error requesting root privileges: {e}")
        return False

def get_current_ssid():
    """
    Extract the SSID of the currently connected Wi-Fi network.
    Forces an English locale to prevent parsing errors on systems with foreign languages.
    """
    try:
        # Create an environment copy and force POSIX/English locale
        env = os.environ.copy()
        env['LC_ALL'] = 'C'

        # nmcli -t (terse output) -f NAME,TYPE connection show --active
        # This prevents us from having to parse heavy tabular data
        result = subprocess.run(
            ["nmcli", "-t", "-f", "NAME,TYPE", "connection", "show", "--active"],
            capture_output=True,
            text=True,
            check=True,
            env=env
        )

        # Output format is expected to be "SSID:802-11-wireless"
        for line in result.stdout.splitlines():
            if "802-11-wireless" in line:
                # rsplit on the last colon in case the SSID itself contains a colon
                parts = line.rsplit(':', 1)
                if len(parts) == 2:
                    return parts[0]
        return None
        
    except FileNotFoundError:
        print("Error: 'nmcli' not found. This script requires NetworkManager.")
        return None
    except Exception as e:
        print(f"Error retrieving SSID: {e}")
        return None

def get_wifi_password(ssid):
    """
    Retrieve the Pre-Shared Key (PSK) for a specific Wi-Fi profile.
    Requires root privileges to execute successfully.
    """
    try:
        env = os.environ.copy()
        env['LC_ALL'] = 'C'

        # nmcli -s (show secrets) -g (get specific field) 
        # This completely eliminates the need to parse text strings manually.
        result = subprocess.run(
            ["nmcli", "-s", "-g", "802-11-wireless-security.psk", "connection", "show", ssid],
            capture_output=True,
            text=True,
            check=False,
            env=env
        )

        if result.returncode == 0:
            password = result.stdout.strip()
            # If the network is Open or uses Enterprise authentication, the output might be empty
            return password if password else None
        return None
        
    except Exception as e:
        print(f"Error retrieving password: {e}")
        return None

def main():
    if sys.platform != "linux":
        print("This script is strictly intended for Linux environments.")
        return 1

    # Privilege check: viewing stored network secrets on Linux requires root access
    if not is_root():
        success = request_root_privileges()
        # Exit the unprivileged instance; the sudo instance will take over
        sys.exit(0 if success else 1)

    print("Running with Root privileges.")
    
    current_ssid = get_current_ssid()

    if not current_ssid:
        print("SSID could not be retrieved. Ensure you have an active Wi-Fi connection.")
        return 1

    print(f"Successfully connected to Wi-Fi network: {current_ssid}")

    password = get_wifi_password(current_ssid)
    
    if password:
        print("-" * 30)
        print(f"Network : {current_ssid}")
        print(f"Password: {password}")
        print("-" * 30)
    else:
        print("Could not retrieve password. The network may be open, or use WPA-Enterprise.")

    return 0

if __name__ == "__main__":
    sys.exit(main())