# Vision-Based Autonomous Lane-Keeping Control System

A real-time vision-guided lane-keeping system built in Python and OpenCV for the **DonkeyCar Simulator**, combining classical computer vision (HSV color segmentation & dual-ROI lookahead) with a dual-lookahead PD lateral controller and curvature-based adaptive speed scheduling.

---

## 🎥 Simulation Demo

[![Watch the Simulation Demo](https://img.youtube.com/vi/lmbv1bfN45w/hqdefault.jpg)](https://youtu.be/lmbv1bfN45w)

> *Click the preview above to watch the full run on YouTube (`https://youtu.be/lmbv1bfN45w`).*

### Real-Time Debug & HSV Mask View
<img width="1920" height="1080" alt="Simulation Debug View" src="https://github.com/user-attachments/assets/982dc633-d3f3-4b61-9e62-85d4c1500243" />

* **Left (`donkey_mask_view`):** Binary HSV color segmentation isolating the yellow left lane line and white right boundary across Near (red box) and Far (blue box) Regions of Interest.
* **Right (`donkey_debug`):** Real-time centroid tracking, reference centerline (cyan), steering output, cross-track error, and throttle telemetry.

---

## ⚙️ System Architecture & Control Pipeline

1. **Image Preprocessing & Dual-ROI Extraction:**
   * Converts RGB frames to HSV color space and applies Gaussian blur (`5x5`) to suppress road texture noise.
   * Extracts two horizontal lookahead bands: **Near ROI** (`y = 75..110 px`) for immediate lateral positioning and **Far ROI** (`y = 60..75 px`) for upcoming curve anticipation.
2. **Histogram Centroid & Occlusion Fallback:**
   * Computes column-wise pixel intensity histograms to locate left (yellow) and right (white) lane centroids.
   * Automatically estimates the lane center using a calibrated pixel offset (`LANE_OFFSET = 45 px`) whenever one boundary line is occluded or out of frame.
3. **Dual-Lookahead PD Lateral Control & Smoothing:**
   * Computes steering angle from near error, far error, and error derivative (`KP_NEAR = 0.004`, `KP_FAR = 0.003`, `KD = 0.035`).
   * Applies an exponential low-pass filter (`α = 0.4`) to eliminate high-frequency steering oscillation.
4. **Adaptive Longitudinal Speed Control:**
   * Dynamically scales throttle between `0.05` and `0.15` inversely proportional to steering magnitude, decelerating smoothly into sharp corners and accelerating on straightaways.

---

## 📊 Quantitative Performance Analysis (MATLAB)

Telemetry logs (`3,218` simulation steps) were post-processed in MATLAB to evaluate tracking accuracy, actuator smoothness, and cornering speed strategy:

<img width="1920" height="1080" alt="MATLAB Telemetry Analysis" src="https://github.com/user-attachments/assets/8902d8ce-c725-4a6e-8d6c-fbb9a50f2954" />

| Metric | Value | Notes |
| :--- | :---: | :--- |
| **Mean Absolute Error (MAE CTE)** | `0.9695` | Steady lane-centering accuracy across straights and curves |
| **Root Mean Square Error (RMSE CTE)** | `1.1332` | Low overall trajectory deviation |
| **Max Cross-Track Error** | `5.5143` | Peak transient error on sharp S-curves |
| **Mean \|Steering\| / Max \|Steering\|** | `0.1546` / `0.5977` | Smooth actuation within `[-0.8, 0.8]` saturation limits |
| **Throttle Range (Min / Mean / Max)** | `0.0500` / `0.1340` / `0.1500` | Speed drops automatically at tight turns (see trajectory heatmap) |

---

## 🚀 How to Run

### Prerequisites
* Windows 10/11 with **DonkeyCar Simulator** (`donkey_sim.exe`)
* Python 3.10+

### Installation & Execution
```bash
# 1. Create and activate virtual environment
python -m venv venv
venv\Scripts\activate

# 2. Install dependencies
pip install opencv-python numpy gymnasium git+[https://github.com/tawnkramer/gym-donkeycar](https://github.com/tawnkramer/gym-donkeycar)

# 3. Run the lane-keeping controller (update SIM_PATH in script if needed)
python "lane_follow_gym.py"
