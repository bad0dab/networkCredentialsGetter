import subprocess
import sys
import re

def is_root():
    """Checks if the script has root access."""
    try:
        result = subprocess.run(['su', '-c', 'id'], capture_output=True, text=True)
        return "uid=0" in result.stdout
    except Exception:
        return False

def get_wifi_credentials():
    if not is_root():
        print("Error: Root access required to read Wi-Fi passwords.")
        print("Please type 'su' in Termux and grant permission, then run again.")
        return None

    try:
        #read the Android Wi-Fi configuration file (Requires Root)
        #path varies by Android version, usually /data/misc/wifi/WifiConfigStore.xml
        cmd = ['su', '-c', 'cat /data/misc/wifi/WifiConfigStore.xml']
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print("Failed to read Wi-Fi config. Is the path correct for your Android version?")
            return None

        content = result.stdout
        
        #simple regex to extract SSID and Password (PreSharedKey)
        ssid_match = re.search(r'<string name="SSID">.*?<string>(.*?)</string>', content)
        pass_match = re.search(r'<string name="PreSharedKey">.*?<string>(.*?)</string>', content)

        if ssid_match and pass_match:
            return ssid_match.group(1), pass_match.group(1)
        else:
            return None, None

    except Exception as e:
        print(f"Error: {e}")
        return None, None

if __name__ == "__main__":
    print("Running on Android/Termux...")
    ssid, password = get_wifi_credentials()
    
    if ssid and password:
        print("-" * 30)
        print(f"Network : {ssid}")
        print(f"Password: {password}")
        print("-" * 30)
    else:
        print("Could not retrieve credentials. Ensure Root is granted.")   


#give root perm android: pkg install proot proot-distro tsu fakeroot parted
#proot -0 login