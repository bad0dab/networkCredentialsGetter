import sys
import os
import subprocess

def run_script(script_name):
    """Executes a specific Python script."""
    if not os.path.exists(script_name):
        print(f"Error: {script_name} not found!")
        return
    
    print(f"Running {script_name}...")
    subprocess.run([sys.executable, script_name])

def main():
    print(f"Detected Platform: {sys.platform}")

    #windows Detection
    if sys.platform == "win32":
        print("Running on Windows...")
        run_script("networkCredentialsGetter-windows.py")

    #android Detection
    elif hasattr(sys, "getandroidapilevel"):
        print("Running on Android...")
        run_script("networkCredentialsGetter-android.py")

    #generic Linux (not implemented yet)
  #  elif sys.platform.startswith("linux"):
   #     print("Running on generic Linux (not Android)...")
    #    run_script("networkCredentialsGetter-linux.py") 

    else:
        print(f"Unsupported OS: {sys.platform}")

if __name__ == "__main__":
    main()   