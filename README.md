# 🎥 Animal Detection System

<p align="center">
  <img src="Animal detection workflow.png" alt="CCTV Health Monitoring System Banner" width="100%">
</p>
### **AI-Powered Multi-Camera CCTV Monitoring, Health Analysis & Intelligent Alerting**
Real-time monitoring of hundreds of enterprise CCTV streams using computer vision edge analytics, automatic camera health diagnostics, statistical anomaly detection, and PostgreSQL-based historical logging.

---

> A real-time multi-camera AI surveillance system that continuously monitors RTSP camera streams, detects animals using YOLO object detection, captures evidence screenshots, and supports automatic traversal recovery using PostgreSQL.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![YOLO](https://img.shields.io/badge/YOLO-Ultralytics-green)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-red)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-blue)
![License](https://img.shields.io/badge/License-MIT-brightgreen)

---

# Table of Contents

- Overview
- Features
- Business Problem
- Solution Overview
- System Workflow
- Project Architecture
- Folder Structure
- Technologies Used
- Detection Pipeline
- Database Design
- Installation
- Configuration
- Running the Project
- Processing Logic
- Detection Logic
- Resume & Traversal Mechanism
- Screenshot Generation
- Outputs
- Performance
- Future Improvements
- License

---

# Overview

This project is a **real-time AI-powered Animal Detection System** designed to monitor multiple CCTV/RTSP cameras simultaneously.

The system automatically:

- Connects to cameras from PostgreSQL
- Verifies camera availability
- Streams multiple cameras together
- Performs batched YOLO inference
- Detects animals
- Filters false positives
- Saves screenshots only after consistent detections
- Displays a live monitoring dashboard
- Stores traversal progress for automatic resume

The application is designed for long-running surveillance environments where hundreds of cameras may need continuous monitoring.

---

# Features

## Multi Camera Monitoring

- Supports unlimited RTSP cameras
- Processes cameras in configurable batches
- Dynamic monitoring grid

---

## AI Animal Detection

Uses YOLO object detection to identify:

- Dog
- Cat
- Cow
- Goat
- Sheep
- Hen
- Duck
- Bird
- Rat
- Frog
- Snake

All detected classes are displayed as a generic label:

```
animal
```

to simplify visualization.

---

## Smart Screenshot System

Screenshots are only saved when:

- confidence > 80%
- detection appears in multiple consecutive frames
- screenshot cooldown interval has passed

This dramatically reduces false positives.

---

## Automatic Resume

The system remembers the last processed camera ID.

After restarting:

- previously completed cameras are skipped
- monitoring resumes automatically
- traversal wraps back to the beginning when finished

---

## Offline Camera Handling

Before opening each RTSP stream:

- connectivity is checked
- offline cameras are skipped
- processing continues without interruption

---

## Live Dashboard

Displays:

- all active cameras
- YOLO detections
- elapsed batch time
- batch size
- tracking results

---

# Business Problem

Large industrial sites, farms, factories, warehouses and wildlife monitoring stations often deploy hundreds of CCTV cameras.

Manual monitoring is:

- expensive
- inefficient
- prone to human error

Operators cannot continuously watch every camera.

This system automates the monitoring process using AI.

---

# Solution Overview

The application continuously performs:

1. Load cameras from PostgreSQL
2. Resume from last processed camera
3. Process cameras in batches
4. Run YOLO tracking
5. Detect animals
6. Validate detections
7. Save screenshots
8. Display monitoring dashboard
9. Save traversal progress

The process repeats continuously.

---

# System Workflow

![Workflow](docs/workflow.png)



High-level flow:

```
Start

↓

Load Cameras

↓

Get Last Traverse ID

↓

Determine Start Camera

↓

Create Ordered Camera List

↓

Process Camera Batch

↓

Open RTSP Streams

↓

Run YOLO Tracking

↓

Check Consistent Detections

↓

Save Screenshots

↓

Update Last Traverse ID

↓

Next Batch

↓

Repeat
```

---

# Project Architecture

```
                PostgreSQL
                     │
                     │
          Load Camera Information
                     │
                     ▼
           Camera Batch Manager
                     │
                     ▼
         RTSP Camera Connections
                     │
                     ▼
        OpenCV Frame Collection
                     │
                     ▼
          YOLO Batch Tracking
                     │
                     ▼
      Detection Consistency Check
                     │
         ┌───────────┴────────────┐
         │                        │
         ▼                        ▼
 Screenshot Saving          Live Display Grid
         │
         ▼
 Update Traverse Progress
```

---

# Folder Structure

```
Animal-Detection-System/

│
├── Screenshots/
│
├── load_camera.py
│
├── animal_detection.py
│
├── yolo26n.pt
│
├── requirements.txt
│
├── README.md
│
└── docs/
      workflow.png
```

---

# Technologies Used

| Technology | Purpose |
|------------|----------|
| Python | Main language |
| OpenCV | Video streaming |
| YOLO (Ultralytics) | Animal detection |
| ByteTrack | Object tracking |
| PostgreSQL | Camera database |
| NumPy | Image processing |
| RTSP | Camera streaming |

---

# Detection Pipeline

```
RTSP Stream

↓

Frame Capture

↓

Resize

↓

Batch Inference

↓

YOLO Tracking

↓

Animal Detection

↓

Confidence Check

↓

Consistency Check

↓

Screenshot

↓

Display
```

---

# Database Design

## cameras

| Column | Description |
|---------|-------------|
| id | Primary key |
| camera_name | Camera name |
| rtsp | RTSP URL |
| is_active | Camera status |

---

## traverse_state

Stores monitoring progress.

| Column | Description |
|---------|-------------|
| id | Primary key |
| last_traverse_id | Last processed camera |
| updated_at | Timestamp |

---

# Installation

Clone repository

```bash
git clone https://github.com/yourusername/Animal-Detection-System.git
```

Enter directory

```bash
cd Animal-Detection-System
```

Install packages

```bash
pip install -r requirements.txt
```

---

# Configuration

Adjust these values in the source code:

```python
BATCH_SIZE = 2

BATCH_TIME = 180

SCREENSHOT_INTERVAL = 10

MIN_CONFIDENCE = 0.80

CONSISTENT_FRAMES = 4
```

---

# Running the Project

Simply execute

```bash
python animal_detection.py
```

---

# Processing Logic

Each execution performs:

```
Load Cameras

↓

Check Online

↓

Open Streams

↓

Read Frames

↓

Batch YOLO Inference

↓

Tracking

↓

Consistency Validation

↓

Save Screenshot

↓

Display Grid

↓

Next Batch
```

---

# Detection Logic

Only detections satisfying **all** conditions trigger screenshots.

```
Confidence > 0.80

AND

Class ∈ Target Classes

AND

Detected for 4 Consecutive Frames

AND

Screenshot Interval Passed
```

Otherwise:

```
Ignore Detection
```

---

# Resume & Traversal Mechanism

The system never starts from the beginning unless required.

Workflow:

```
Database

↓

Get Last Camera ID

↓

Locate Next Camera

↓

Continue Processing

↓

Update Last Camera ID

↓

Next Run Resumes Automatically
```

If all cameras have already been processed:

```
Wrap to Camera 1
```

---

# Screenshot Generation

Screenshots are stored as

```
Screenshots/

cameraID_cameraName_timestamp.jpg
```

Example

```
12_MainGate_20260101_102030_124.jpg
```

---

# Outputs

## Live Monitoring Grid

Displays:

- all active cameras
- detections
- tracking boxes
- elapsed time

---

## Screenshots

Automatically saved for verified detections.

---

## Console Logs

Example:

```
Processing Batch...

Camera 12 Online

Frames Processed: 3250

Screenshots Saved: 6

Saved Last Traverse ID: 14
```

---

# Performance

Optimizations included:

- Batched YOLO inference
- ByteTrack tracking
- CPU execution
- Consecutive-frame validation
- Dynamic grid resizing
- Offline camera skipping
- Automatic resume
- Configurable batch size

---

# Future Improvements

- GPU acceleration
- Web dashboard
- Email alerts
- SMS notifications
- Telegram bot integration
- Live REST API
- Docker deployment
- Kubernetes support
- Cloud storage
- Multi-threaded streaming
- Redis queue
- RabbitMQ messaging
- Object counting
- Animal species statistics
- Video recording

---

# License

This project is licensed under the MIT License.

---

# Author

**Rafi Afsan**

AI Engineer | Computer Vision | Deep Learning | Video Analytics

---

## ⭐ If you found this project useful, consider giving it a star on GitHub.
