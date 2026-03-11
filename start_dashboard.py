import subprocess
import sys
import os

# Get the path to the main_dashboard.py script
dashboard_script_path = os.path.join(os.path.dirname(__file__), "main_dashboard.py")

# Command to run the dashboard
cmd = [sys.executable, dashboard_script_path]

print(f"Starting Mini Project Dashboard via: {' '.join(cmd)}")

# Run the dashboard as a subprocess
subprocess.run(cmd)
