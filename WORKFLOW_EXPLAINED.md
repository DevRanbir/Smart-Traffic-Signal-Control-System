# Smart Traffic Signal Control System - How It Works

This file explains:
- which command runs what
- which module uses which data
- what you see in SUMO GUI
- what you see in the Dashboard
- what the ML part does (and does not do)

## 1) Main runtime flow

There are 3 major runtime parts:

1. Simulation engine
- File: simulation_module/sim_engine.py
- Runs SUMO through TraCI
- Controls traffic lights based on selected mode
- Writes final metrics to results.json

2. Vision API (optional, for vision_linked mode)
- File: vision_module/vision_api.py
- Runs YOLOv8 on camera/video frames
- Exposes counts at HTTP endpoint: /get_traffic_count

3. Dashboard
- File: dashboard/app.py
- Reads results.json
- Shows charts, KPI cards, CO2 numbers, and map

## 2) Commands and what each one does

python run_all.py
- Runs simulation first
- Then launches dashboard
- Default mode is adaptive

python run_all.py --mode adaptive
- Uses rule-based adaptive signal timing
- No camera injection

python run_all.py --mode static
- Uses fixed/default signal behavior
- Useful baseline comparison

python run_all.py --mode vision_linked --live-cam 0
- Enables camera-linked mode
- 0 means local webcam
- Vision API counts are used to inject vehicles into SUMO

python run_all.py --mode vision_linked --live-cam "http://..." 
- Same as above, but uses an IP camera/video stream URL

python run_all.py --gui
- Opens SUMO GUI window so you can watch the simulation live

python run_all.py --sim-only
- Runs only simulation, no dashboard launch

python run_all.py --skip-sim
- Launches only dashboard using existing results.json

python simulation_module/sim_engine.py
- Runs simulation engine directly
- Mode comes from environment variable SIM_MODE (if set)

streamlit run dashboard/app.py
- Runs dashboard only
- It reads metrics from existing results.json

cd vision_module
uvicorn vision_api:app --reload --port 8000
- Starts Vision API server
- Needed for vision_linked mode to fetch live counts

## 3) Which module uses which data

Global config
- File: config.py
- Provides paths and settings used by all modules
- Important values:
  - SIM_CONFIG -> simulation_module/osm.sumocfg
  - RESULTS_FILE -> results.json
  - VIDEO_PATH -> data/traffic.mp4 or LIVE_CAM_URL
  - YOLO_MODEL -> vision_module/yolov8n.pt
  - DETECTION_CLASSES -> [2, 5, 7] (car, bus, truck)

Simulation data inputs
- simulation_module/osm.sumocfg
- simulation_module/osm.net.xml
- simulation_module/osm.rou.xml
- simulation_module/osm.trips.xml

Vision data inputs
- Video source from config.VIDEO_PATH
- YOLO model from config.YOLO_MODEL

Dashboard data inputs
- results.json (primary source)
- simulation_module/osm.net.xml (for map/junction plotting)

Simulation output
- results.json containing:
  - mode
  - simulation_steps
  - wall_clock_seconds
  - total_vehicles
  - total_delay
  - avg_delay_per_vehicle
  - baseline_idle_time
  - ai_idle_time
  - idle_time_saved
  - saved_co2_kg
  - emission_factor
  - traffic_lights_count
  - corridors
  - step_data (time-series for charts)

## 4) What is shown in SUMO GUI

When you run with --gui:
- You see the actual SUMO simulation scene
- Roads/intersections from your SUMO network
- Vehicles moving on lanes
- Traffic lights changing phases

In adaptive or vision_linked mode:
- Signal durations are adjusted every 20 simulation steps based on congestion score

In vision_linked mode additionally:
- Every 30 steps, camera-based lane counts are used to inject extra vehicles
- This changes traffic pressure in the live simulation

## 5) What is shown in Dashboard

Dashboard reads results.json and shows:

Top KPI cards
- Total Processed -> total_vehicles
- CO2 Mitigated -> saved_co2_kg
- Avg Est. Delay -> avg_delay_per_vehicle
- Engine Runtime -> wall_clock_seconds

Charts (from step_data)
- Active Fleet vs Idle/Queue over steps
- Congestion Ratio = idle_vehicles / active_vehicles
- Cumulative total delay trend

Environmental tab
- CO2 gauge and summary table
- Map of traffic lights from osm.net.xml

Core Data tab
- Raw JSON summary
- Raw time-series table

Important behavior
- Dashboard is file-driven (results.json)
- It is not directly subscribed to live TraCI stream
- It shows latest saved simulation output
- Auto-refresh only re-reads results.json more often

## 6) What "live data from SUMO" means here

Two different "live" concepts exist:

1. Live simulation view
- SUMO GUI is truly live while simulation is running

2. Dashboard data refresh
- Dashboard reflects saved file data
- It updates when results.json is updated
- In current code, results.json is written at the end of simulation run

So currently:
- SUMO GUI = real-time visual simulation
- Dashboard = latest saved run metrics

## 7) What the ML part is doing

ML component
- YOLOv8 object detection in vision_module/vision_api.py
- Detects vehicles from video frames
- Returns per-lane counts and total count via API

How ML affects simulation
- In vision_linked mode, sim_engine fetches lane counts from Vision API
- dynamic_routes injects vehicles into SUMO based on those counts

What ML is NOT doing currently
- It is not directly optimizing signal timings with a learned model
- Signal timing logic is rule-based scoring (queue, wait time, density)
- No reinforcement learning policy is used for traffic light control in current code

## 8) Exact control logic currently used

Adaptive scoring in simulation_module/sim_engine.py:
- score = (queue * 2.0) + (wait * 1.5) + (density * 1.0)

Phase duration mapping:
- score > 100 -> 55s
- score > 50 -> 45s
- score > 20 -> 35s
- score > 10 -> 25s
- else -> 15s

Frequency:
- signal optimization: every 20 steps
- vision injection: every 30 steps (vision_linked only)
- dashboard series capture: every 10 steps

## 9) If you want dashboard to be truly live with SUMO

Current implementation writes final results at end.
For near-live dashboard updates, sim_engine can be changed to write partial results.json periodically (for example every 10 or 20 steps). Then dashboard auto-refresh can show near-real-time progress.
