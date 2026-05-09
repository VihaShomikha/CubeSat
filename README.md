# CubeSat Cloud CNN

An end-to-end TinyML workflow for onboard cloud classification in a CubeSat imaging pipeline. The project trains a
lightweight CNN, exports evaluation artifacts, and prepares for later TFLite deployment.

## Project goals

- Reduce downlink bandwidth by filtering cloud-obscured imagery on orbit.
- Train a small CNN that fits MCU constraints (INT8 model target below 500 KB).
- Provide a reproducible pipeline from dataset to evaluation reports.

## Architecture overview

```mermaid
flowchart LR
    A[Camera Capture] --> B[Preprocess 64x64 + Normalize]
    B --> C[CNN Inference]
    C --> D{Decision Engine}
    D -->|Downlink| E[Transmit Queue]
    D -->|Discard| F[Drop Frame]
    D -->|Review| G[Manual Review Queue]
    D -->|Priority| H[Priority TX Queue]
    E --> I[Ground Station Storage]
```

## Hardware concept diagram (logical)

```mermaid
flowchart TB
    subgraph Satellite "CubeSat (Onboard)"
        CAM[Camera Module OV2640]
        SENSORS[I2C Sensors: MPU-6050, BME280, BH1750]
        MCU[ESP32-CAM MCU]
        RF_TX[RF Transmitter / LoRa]
        
        CAM -->|SCCB/DVP| MCU
        SENSORS -->|I2C Bus 2| MCU
        MCU -->|Inference & Decision| RF_TX
    end
    subgraph Ground "Ground Station"
        RF_RX[RF Receiver / SDR]
        PICO[PICO-PI REV:B1 SBC]
        DB[Mission Storage]
        
        RF_RX -->|USB/UART| PICO
        PICO --> DB
    end
    RF_TX -->|RF Link| RF_RX
```

## Hardware Components List

**Onboard Hardware:**
1. **ESP32-CAM (AI-Thinker)** - Primary MCU with 4MB PSRAM. *Note: GPIOs are very tight. The SD card must be run in 1-bit mode or left unused to free pins (e.g., GPIO 13, 14, 15) for the sensor I2C bus.*
2. **ESP32-CAM-MB programmer shield** - For programming and serial monitoring.
3. **Camera:** OV2640 (included with ESP32-CAM)
4. **Sensors (on a shared secondary I2C bus):**
   - MPU-6050 (GY-521) - 6-DoF Accelerometer & Gyroscope
   - BME280 - Temperature, Humidity, & Pressure
   - BH1750 (GY-302) - Light Sensor
5. **Prototyping:** 400 tie-point breadboard, Jumper wires (M-M, M-F, 40 pcs each), Zero PCB 5x7cm (2 pcs).
6. **Passives:** 4.7kΩ resistors (for I2C pull-ups), 100μF electrolytic capacitors, 100nF ceramic capacitors.

**Ground Station:**
1. **PICO-PI REV:B1 (TechNexion i.MX7 Linux SBC)** - Edge computer for receiving and storing data.
2. **RF Receiver:** (e.g., LoRa module or USB Software Defined Radio) - Required to capture the signal sent by the CubeSat.

**Compatibility Note:**
The **Custom CNN (~146 KB INT8)** fits within the ESP32-CAM's constraints when using TensorFlow Lite for Microcontrollers. The **ResNet50 model (~100 MB)** is strictly for offline analysis and **will not** fit on the ESP32-CAM. If you require more GPIO flexibility or plan to use the SD card simultaneously with sensors, consider upgrading to an **ESP32-S3 Camera Board** or **Arduino Portenta H7**.

## Repository structure (GitHub)

```
CubeSat/
  scripts/
  web/
  requirements.txt
  README.md
  .gitignore
```

## Setup

1. Create and activate a virtual environment:
   - `python -m venv cubesat_env`
   - `cubesat_env\Scripts\activate`
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Kaggle token (for dataset download):
   - Place `kaggle.json` at `%USERPROFILE%\.kaggle\kaggle.json`

Note: `data/`, `models/`, and `reports/` are generated locally and are excluded by `.gitignore`.

## Step 1 - Dataset build (automated)

1. Download 38-Cloud:
   - `python scripts/a2_kaggle_download_38cloud.py --out data/kaggle/38cloud`
2. Build 4-class dataset:
   - `python scripts/a2_build_from_38cloud.py --dataset-root data/kaggle/38cloud --out data/raw --max-per-class 2000`
3. Create splits + manifest:
   - `python scripts/a2_prepare_dataset.py --raw data/raw --out data/splits --seed 1337 --train 0.70 --val 0.15 --test 0.15`

Outputs:

- `data/raw/<class>` images
- `data/splits/{train,val,test}/<class>`
- `data/manifest.csv`

## Step 2 - Training

Run:

`python scripts/a3_train_model.py --data-dir data/splits --out models/cloud_cnn.h5 --epochs 10 --batch-size 16 --img-size 224 --backbone resnet50 --learning-rate 1e-4 --use-class-weights`

Outputs:

- `models/cloud_cnn.h5`
- `reports/a3_history.json`
- `reports/a3_training_curves.png`
- `reports/a3_class_names.json`

## Step 3 - Evaluation

Run:

`python scripts/a4_evaluate_model.py --data-dir data/splits --model models/cloud_cnn.h5 --img-size 224 --backbone resnet50`

Outputs:

- `reports/a4_metrics.json`
- `reports/a4_classification_report.txt`
- `reports/a4_classification_report.json`
- `reports/a4_confusion_matrix.csv`
- `reports/a4_confusion_matrix.png`

## Step 4 - Export TFLite (A5)

Run:

`python scripts/a5_export_tflite.py --model models/cloud_cnn.h5 --data-dir data/splits/train --out models/cloud_cnn_int8.tflite --img-size 224 --backbone resnet50`

Outputs:

- `models/cloud_cnn_int8.tflite`
- `reports/a5_tflite_export.json`

## Step 5 - Convert to TensorFlow.js (A6)

Run:

`python scripts/a6_convert_tfjs.py --model models/cloud_cnn.h5 --out web/model`

Outputs:

- `web/model/model.json`
- `web/model/group1-shard*.bin`

## Step 6 - Run the web demo (A7)

**No separate backend is required.** The browser loads TensorFlow.js and runs inference entirely in the page. You only need a local static file server so the browser can fetch `model.json` (avoid opening `index.html` as a `file://` URL).

1. Complete Step 5 so `web/model/model.json` exists (and any weight shards next to it).
2. From the project root, activate your venv, then start a server **with `web` as the working directory**:
   - `cd web`
   - `python -m http.server 8000`
3. Open `http://localhost:8000` (not `127.0.0.1` vs `localhost` mix-ups are fine; keep one host).
4. **Wait** until the status line says the model loaded. The exported model is a **TF.js GraphModel** (from SavedModel); the first download and compile can take **1–3 minutes** on a typical laptop CPU because ResNet50 is large.
5. Prefer **Upload image** (local file). **Image URL** only works if the image host sends CORS headers allowing your origin; otherwise the canvas stays empty or tainted.
6. After load, use Upload / URL / Webcam; probabilities and **DOWNLINK / DISCARD / REVIEW / PRIORITY** update in the page.

**Mission statistics — bandwidth metrics**

- **Bandwidth conserved %** — Share of processed frames that did **not** receive a **routine DOWNLINK** decision (i.e. anything except “clear enough for automatic science downlink”). This answers “how often did we avoid treating the frame as a routine full-res science product?”
- **Hard skip % (DISCARD only)** — Share classified **DISCARD** (drop frame, transmit nothing). Use this when you want the strictest “bytes saved” story.

The older label “Bandwidth saved %” counted **only DISCARD**, so three images that never hit DISCARD (e.g. all DOWNLINK / REVIEW / PRIORITY) showed **0%** even though the pipeline was working.

**Demo images (repo root and `demo/`)**

Synthetic PNGs for quick testing (model may not match training labels—swap in real **38-Cloud** crops for predictable classes):

- `demo_clear.png`, `demo_cloudy.png`, `demo_storm.png` — also under `demo/`  
- Regenerate: `python scripts/gen_demo_images.py`

**If the page stays on “Loading model”:** ensure Step 5 completed without errors and refresh once. The demo uses `tf.loadGraphModel` (not `loadLayersModel`) to match the converter output.

## Testing guidance

- **Training check**: inspect `reports/a3_history.json` for `val_accuracy`.
- **Evaluation check**: inspect `reports/a4_metrics.json` and confusion matrix outputs.

## Current results (latest run)

- **Validation accuracy (A3)**: ~0.859
- **Test accuracy (A4)**: ~0.858

## Notes

- The primary dataset (38-Cloud) is large (about 12.2 GB compressed). Ensure sufficient disk space.
- TensorFlow on native Windows uses CPU; GPU acceleration is optional and not required.
- ResNet50 improves accuracy but is heavy; swap to the custom CNN for MCU-sized models.
- TF.js conversion exports a SavedModel to `models/cloud_cnn_savedmodel`.
