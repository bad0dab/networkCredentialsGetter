import sys
import os
import subprocess

def run_script(script_name):
    """
    Executes a specific OS-targeted Python script.
    Using sys.executable guarantees the child process inherits the exact same 
    Python environment/virtualenv as the parent dispatcher.
    """
    if not os.path.exists(script_name):
        print(f"Error: Target payload '{script_name}' not found in the current directory!")
        return
    
    print(f"[*] Executing {script_name}...")
    print("=" * 40)
    
    # Execute the script and wait for completion
    try:
        subprocess.run([sys.executable, script_name], check=True)
    except subprocess.CalledProcessError as e:
        print(f"\n[!] Script exited with an error code: {e.returncode}")
    except KeyboardInterrupt:
        print("\n[!] Execution interrupted by user.")

def is_android():
    """
    Bulletproof Android detection.
    Checks for the Python compilation attribute OR common Android environment variables
    like ANDROID_ROOT or the Termux-specific PREFIX.
    """
    has_api = hasattr(sys, "getandroidapilevel")
    has_env = "ANDROID_ROOT" in os.environ or "ANDROID_DATA" in os.environ
    return has_api or has_env

def main():
    print(f"[*] Base Platform Detected: {sys.platform}")

    #  Windows Detection
    if sys.platform == "win32":
        print("[*] Target OS confirmed: Windows.")
        run_script("networkCredentialsGetter-windows.py")

    #  Android Detection (Must precede generic Linux check)
    elif is_android():
        print("[*] Target OS confirmed: Android (Termux/Native).")
        run_script("networkCredentialsGetter-android.py")

    #  Generic Linux Detection (Fedora, Debian, Arch, etc.)
    elif sys.platform.startswith("linux"):
        print("[*] Target OS confirmed: Generic Linux.")
        run_script("networkCredentialsGetter-linux.py") 

    #  macOS Detection (For future-proofing)
    elif sys.platform == "darwin":
        print("[*] Target OS confirmed: macOS.")
        print("[-] macOS payload not yet implemented.")
        # run_script("networkCredentialsGetter-macos.py")

    else:
        print(f"[!] Unsupported OS architecture: {sys.platform}")

if __name__ == "__main__":
    main()