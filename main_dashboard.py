from flask import Flask, render_template, jsonify
import subprocess
import os
import sys
import time
import signal
import psutil # For more robust process checking

app = Flask(__name__)

# Dictionary to hold information about running processes
# Key: app_name, Value: {"process": subprocess.Popen_obj, "port": int}
running_processes = {}

# Configuration for each sub-project
# "script_path": path relative to the project root
# "default_port": default port if not specified via FLASK_RUN_PORT env var
# "is_orchestrator": True if the script itself starts multiple apps (like my_app/run.py)
APP_CONFIGS = {
    "my_app_group": {
        "script_path": os.path.join("my_app", "run.py"),
        "default_port": 5003, # This is the main app in my_app/run.py
        "is_orchestrator": True,
        "description": "Orchestrates app1 to app5 (ports 5000-5005). Access main app at 5003."
    },
    "count_app": {
        "script_path": os.path.join("count", "app.py"),
        "default_port": 5006,
        "is_orchestrator": False,
        "description": "Object detection and counting."
    },
    "eyeball_app": {
        "script_path": os.path.join("Eye Ball", "app.py"),
        "default_port": 5007,
        "is_orchestrator": False,
        "description": "Eye tracking and direction detection."
    },
    "face_spoofing_app": {
        "script_path": os.path.join("face spoofing", "app.py"),
        "default_port": 5008,
        "is_orchestrator": False,
        "description": "Face spoofing detection."
    },
    "head_app": {
        "script_path": os.path.join("head", "app.py"),
        "default_port": 5009,
        "is_orchestrator": False,
        "description": "Head pose estimation."
    },
    "mouth_app": {
        "script_path": os.path.join("Mouth", "app.py"),
        "default_port": 5010,
        "is_orchestrator": False,
        "description": "Mouth open/close detection."
    },
}

# Ensure the main Flask app has a port for itself, e.g., 8000
DASHBOARD_PORT = 8000

@app.route('/')
def index():
    # Pass app configurations and running status to the template
    apps_info = []
    for app_name, config in APP_CONFIGS.items():
        status = "Running" if app_name in running_processes and running_processes[app_name]["process"].poll() is None else "Stopped"
        port = running_processes[app_name]["port"] if app_name in running_processes else config["default_port"]
        apps_info.append({
            "name": app_name,
            "description": config["description"],
            "status": status,
            "port": port,
            "url": f"http://localhost:{port}" if not config["is_orchestrator"] else f"http://localhost:{config['default_port']}", # my_app has its own internal mapping
            "can_start": status == "Stopped",
            "can_stop": status == "Running"
        })
    return render_template('dashboard.html', apps=apps_info, dashboard_port=DASHBOARD_PORT)

@app.route('/status/<app_name>')
def get_app_status(app_name):
    if app_name not in APP_CONFIGS:
        return jsonify({"success": False, "message": "App not found"}), 404

    config = APP_CONFIGS[app_name]
    status = "Running" if app_name in running_processes and running_processes[app_name]["process"].poll() is None else "Stopped"
    port = running_processes[app_name]["port"] if app_name in running_processes else config["default_port"]
    return jsonify({
        "name": app_name,
        "status": status,
        "port": port,
        "url": f"http://localhost:{port}" if not config["is_orchestrator"] else f"http://localhost:{config['default_port']}",
    })

@app.route('/status')
def get_all_statuses():
    apps_status = []
    for app_name, config in APP_CONFIGS.items():
        status = "Running" if app_name in running_processes and running_processes[app_name]["process"].poll() is None else "Stopped"
        port = running_processes[app_name]["port"] if app_name in running_processes else config["default_port"]
        apps_status.append({
            "name": app_name,
            "status": status,
            "port": port,
            "url": f"http://localhost:{port}" if not config["is_orchestrator"] else f"http://localhost:{config['default_port']}",
        })
    return jsonify(apps_status)

@app.route('/start/<app_name>')
def start_app(app_name):
    if app_name not in APP_CONFIGS:
        return jsonify({"success": False, "message": "App not found"}), 404

    if app_name in running_processes and running_processes[app_name]["process"].poll() is None:
        return jsonify({"success": False, "message": f"{app_name} is already running"}), 409

    config = APP_CONFIGS[app_name]
    script_path = os.path.join(os.path.dirname(__file__), config["script_path"])
    port = config["default_port"]

    cmd = [sys.executable, script_path]
    env = os.environ.copy()
    env['FLASK_RUN_PORT'] = str(port)
    env['FLASK_ENV'] = 'development'
    
    try:
        process = subprocess.Popen(cmd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) # Redirect output for cleaner dashboard logs
        # For debugging: process = subprocess.Popen(cmd, env=env, stdout=sys.stdout, stderr=sys.stderr)
        running_processes[app_name] = {"process": process, "port": port}
        # Give the app a moment to start
        time.sleep(2)
        return jsonify({"success": True, "message": f"{app_name} started on port {port}"})
    except Exception as e:
        return jsonify({"success": False, "message": f"Error starting {app_name}: {str(e)}"}), 500

@app.route('/stop/<app_name>')
def stop_app(app_name):
    if app_name not in running_processes or running_processes[app_name]["process"].poll() is not None:
        return jsonify({"success": False, "message": f"{app_name} is not running"}), 409

    process_info = running_processes[app_name]
    process = process_info["process"]

    try:
        # Terminate the process and its children
        parent = psutil.Process(process.pid)
        for child in parent.children(recursive=True):
            child.terminate()
        parent.terminate()

        # Give it some time to terminate
        time.sleep(1)
        if process.poll() is None:
            # If still running, force kill
            parent.kill()
            print(f"Force killed process {process.pid} for {app_name}")
        
        del running_processes[app_name]
        return jsonify({"success": True, "message": f"{app_name} stopped"})
    except psutil.NoSuchProcess:
        del running_processes[app_name] # Process already gone
        return jsonify({"success": True, "message": f"{app_name} was already stopped (no such process)"})
    except Exception as e:
        return jsonify({"success": False, "message": f"Error stopping {app_name}: {str(e)}"}), 500

# Cleanup for when the main dashboard process exits
def shutdown_handler(sig, frame):
    print("\nShutting down dashboard and all running sub-processes...")
    for app_name in list(running_processes.keys()): # Iterate over a copy
        try:
            process_info = running_processes[app_name]
            process = process_info["process"]
            parent = psutil.Process(process.pid)
            for child in parent.children(recursive=True):
                child.terminate()
            parent.terminate()
            time.sleep(1)
            if process.poll() is None:
                parent.kill()
        except psutil.NoSuchProcess:
            pass # Process already gone
        except Exception as e:
            print(f"Error during shutdown of {app_name}: {e}")
    sys.exit(0)

signal.signal(signal.SIGINT, shutdown_handler)
signal.signal(signal.SIGTERM, shutdown_handler)


if __name__ == '__main__':
    app.run(debug=True, port=DASHBOARD_PORT, use_reloader=False)
