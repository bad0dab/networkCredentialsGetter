import subprocess
import sys

TARGET_SSID = "bado-underground"


def get_saved_profiles():
    """Return a list of saved Wi-Fi profile names on Windows."""
    result = subprocess.run(
        ["netsh", "wlan", "show", "profiles"],
        capture_output=True,
        text=True,
        check=False,
    )

    profiles = []
    for line in result.stdout.splitlines():
        if "All User Profile" in line:
            _, profile_name = line.split(":", 1)
            profiles.append(profile_name.strip())
    return profiles


def is_connected_to(ssid):
    """Check whether the current Wi-Fi interface is connected to the given SSID."""
    result = subprocess.run(
        ["netsh", "wlan", "show", "interfaces"],
        capture_output=True,
        text=True,
        check=False,
    )
    return ssid in result.stdout


def connect_to_profile(ssid):
    """Connect to a saved Wi-Fi profile by SSID."""
    print(f"Trying to connect to: {ssid}")
    result = subprocess.run(
        ["netsh", "wlan", "connect", f"name={ssid}"],
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode == 0:
        print(f"Connected to {ssid} successfully.")
    else:
        print("Connection failed.")
        print(result.stderr.strip() or result.stdout.strip())


if __name__ == "__main__":
    if sys.platform != "win32":
        print("This script is intended for Windows systems using netsh.")
        sys.exit(1)

    saved_profiles = get_saved_profiles()

    if TARGET_SSID not in saved_profiles:
        print(f"Wi-Fi profile '{TARGET_SSID}' was not found.")
        print("Please update TARGET_SSID with a saved network name or create the profile first.")
        sys.exit(1)

    if is_connected_to(TARGET_SSID):
        print(f"Already connected to {TARGET_SSID}.")
    else:
        connect_to_profile(TARGET_SSID)
