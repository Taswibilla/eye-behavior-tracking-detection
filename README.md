# MINI PROJECT

This repository contains a collection of small Python projects, now orchestrated via a central web dashboard.

## Project Setup

### Prerequisites

*   Python 3.9+
*   **Data Files (Crucial for Application Functionality):**
    *   `shape_predictor_68_face_landmarks.dat`: Required by "Eye Ball", "Mouth", `my_app/app2`, and `my_app/app4` applications. This file needs to be placed in the following directories:
        *   `Eye Ball/`
        *   `Mouth/`
        *   `my_app/app2/`
        *   `my_app/app4/`
    *   **YOLO files for `count` and `my_app/app1`:**
        *   `count/yolov3.weights`
        *   `count/yolov3.cfg`
        *   `count/coco.names`
        *   `my_app/app1/yolov3.weights`
        *   `my_app/app1/yolov3.cfg`
        *   `my_app/app1/coco.names`
        Ensure these files are present in their respective directories.
    *   **Object Detection Model files for `my_app/app5`:**
        *   `my_app/app5/ssd_mobilenet_v3_large_coco_2020_01_14.pbtxt`
        *   `my_app/app5/frozen_inference_graph.pb`
        *   `my_app/app5/coco.names`
        Ensure these files are present in the `my_app/app5/` directory.

### Installation

1.  Navigate to the root of the project directory:
    ```bash
    cd /path/to/MINI PROJECT
    ```
2.  Create a Python virtual environment (if you haven't already):
    ```bash
    python -m venv venv
    ```
3.  Activate the virtual environment:
    ```bash
    source venv/bin/activate
    ```
    On Windows, use:
    ```powershell
    .\venv\Scripts\activate
    ```
4.  Install all project dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## Running the Mini-Project Dashboard

To start the central dashboard and manage all mini-applications, execute the `start_dashboard.py` script from the project root:

```bash
python start_dashboard.py
```

The dashboard will be accessible in your web browser at `http://localhost:8000`. From there, you can individually start and stop each sub-project.

**Application Ports (when launched from the dashboard):**

*   **my_app_group:** (Launches `my_app/run.py` which orchestrates its own apps)
    *   Main app: `http://localhost:5003`
    *   Internal apps: `http://localhost:5000` (`app1`), `http://localhost:5001` (`app2`), `http://localhost:5002` (`app3`), `http://localhost:5004` (`app4`), `http://localhost:5005` (`app5`)
*   **count_app:** `http://localhost:5006`
*   **eyeball_app:** `http://localhost:5007`
*   **face_spoofing_app:** `http://localhost:5008`
*   **head_app:** `http://localhost:5009`
*   **mouth_app:** `http://localhost:5010`

Press `Ctrl+C` in the terminal where `start_dashboard.py` is running to gracefully shut down the dashboard and all launched sub-applications.
