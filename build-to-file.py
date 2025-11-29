import subprocess
import os
import sys

# --- CONFIGURATION ---
# IMPORTANT: Replace 'your_gui_app.py' with the name of the main Python file 
# you want PyInstaller to package. This file must exist in the same directory.
TARGET_SCRIPT_NAME = "time-tracker.py"

# PyInstaller flags
PYINSTALLER_COMMAND = [
    "pyinstaller",
    "--noconsole",      # Prevents the console/terminal window from opening
    "--onefile",        # Optional: Packs everything into a single executable file
    TARGET_SCRIPT_NAME
]
# --- END CONFIGURATION ---


def run_pyinstaller_in_script_dir():
    """
    Changes the current working directory to the location of this script
    and executes the PyInstaller build command.
    """
    # 1. Determine the script's directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Check if the target script exists
    target_path = os.path.join(script_dir, TARGET_SCRIPT_NAME)
    if not os.path.exists(target_path):
        print(f"Error: Target script not found at {target_path}")
        print("Please update the TARGET_SCRIPT_NAME variable in this file.")
        sys.exit(1)

    print(f"--- Starting PyInstaller Build ---")
    print(f"Target Script: {TARGET_SCRIPT_NAME}")
    print(f"Build Command: {' '.join(PYINSTALLER_COMMAND)}")
    print(f"Running from Directory: {script_dir}")
    
    # 2. Change the current working directory
    try:
        os.chdir(script_dir)
    except OSError as e:
        print(f"Error changing directory: {e}")
        sys.exit(1)

    # 3. Execute the command
    try:
        # We use check=True to raise an error if the command fails
        result = subprocess.run(PYINSTALLER_COMMAND, check=True, capture_output=False, text=True)
        
        print("\n--- Build Successful ---")
        print(f"Executable created in the 'dist' directory.")
        
    except subprocess.CalledProcessError as e:
        print("\n--- PyInstaller Build FAILED ---")
        print(f"Return Code: {e.returncode}")
        print(f"Check the output for errors.")
    except FileNotFoundError:
        print("\n--- PyInstaller Not Found ---")
        print("Error: 'pyinstaller' command not found.")
        print("Please ensure PyInstaller is installed (e.g., pip install pyinstaller).")


if __name__ == "__main__":
    run_pyinstaller_in_script_dir()
