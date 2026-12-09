# Installation Guide

This guide describes the system requirements, installation process, environment configuration, and usage of Wild AI.

## Prerequisites

### System Requirements

| Requirement | Description |
|---|---|
| Python | Application runtime |
| pip | Python package manager |
| venv | Python virtual environment |
| FFmpeg | Video decoding and frame extraction |

### Python Dependencies

| Package | Description |
|---|---|
| python-dotenv | Environment variable management |
| NumPy | Video frame representation and manipulation |
| yt-dlp | Video stream URL extraction |
| PyTorch | Deep learning and AI model inference |
| torchvision | Image transformations and computer vision |
| ultralytics | YOLO-based wildlife detection and tracking |
| opencv-python | Image processing and animal crop extraction |
| lap | Linear assignment for multi-object tracking |
| open-clip-torch | CLIP and BioCLIP model integration |
| Pillow | Image loading and preprocessing |

### Python Standard Library

| Module | Description |
|---|---|
| sqlite3 | Species catalog and prediction persistence |
| json | JSON response processing |
| urllib | External API communication |
| pathlib | Filesystem path management |
| uuid | Unique processing run identifiers |
| argparse | Command-line argument processing |
| contextlib | Resource and connection management |
| datetime | UTC timestamps and scene identifiers |
| subprocess | FFmpeg process execution |
| time | API rate limiting and performance measurement |

### External Services

- YouTube Data API v3
- Google Cloud API key

### AI Models

| Model | Architecture | Task | Source |
|---|---|---|---|
| MegaDetector V6 Extra | YOLOv10 | Wildlife detection | MegaDetector |
| CLIP | ViT-B/32 | General-purpose species classification | OpenAI |
| BioCLIP V1 | ViT-B/16 | Biological species classification | Imageomics |

All models use pre-trained weights and perform inference
without requiring additional training.

CLIP and BioCLIP perform zero-shot species classification
using a shared species catalog.

ByteTrack is used for multi-object tracking.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Elsilaves/wild-ai.git
cd wild-ai
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

**Windows (PowerShell)**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
source .venv/bin/activate
```

### 4. Install Python dependencies

```bash
python -m pip install -r docs/requirements.txt
```

### 5. Install FFmpeg

**Windows**

```powershell
winget install Gyan.FFmpeg
```

**macOS**

```bash
brew install ffmpeg
```

**Ubuntu / Debian**

```bash
sudo apt update
sudo apt install ffmpeg
```

Verify the installation:

```bash
ffmpeg -version
```

### 6. Install Git LFS

Git Large File Storage is used to manage large AI model files.

**Windows**

```powershell
winget install GitHub.GitLFS
```

**macOS**

```bash
brew install git-lfs
```

**Ubuntu / Debian**

```bash
sudo apt install git-lfs
```

Initialize Git LFS and download the model files:

```bash
git lfs install
git lfs pull
```

Verify the installation:

```bash
git lfs version
git lfs ls-files
```

## Configuration

Create a `.env` file based on the provided `.env.example` file.

**Windows (PowerShell)**

```powershell
Copy-Item .env.example .env
```

**Linux / macOS**

```bash
cp .env.example .env
```

Configure the required environment variables:

```dotenv
YOUTUBE_API_KEY=your_youtube_api_key_here
VIDEO_ID=your_video_id_here
```

| Variable | Description |
|---|---|
| YOUTUBE_API_KEY | Google Cloud API key with access to YouTube Data API v3 |
| VIDEO_ID | YouTube video or live stream identifier |

Never commit the `.env` file or expose API credentials.

## Usage

### Complete Processing Pipeline

Execute the complete wildlife detection, tracking,
classification, and comparison pipeline:

```bash
python main.py
```

The pipeline performs the following operations:

1. Retrieve camera metadata.
2. Extract video frames using FFmpeg.
3. Detect animals using MegaDetector V6.
4. Track detected animals using ByteTrack.
5. Extract the highest-confidence crop for each tracked animal.
6. Classify animal crops using CLIP.
7. Classify animal crops using BioCLIP.
8. Store classification predictions in SQLite.
9. Compare stored model predictions.
10. Display processing statistics.

### Camera Status

Retrieve video metadata and live broadcast status:

```bash
python camera_status.py
```

### Frame Reader

Extract and process video frames:

```bash
python frame_reader.py
```

### Wildlife Detection and Tracking

Detect animals, assign tracking identifiers, and save
animal crops:

```bash
python validate_detections.py
```

### Species Catalog

Initialize or load the local species catalog:

```bash
python -m catalog.species_catalog
```

### CLIP Classification

Classify animal crops using OpenAI CLIP:

```bash
python clip_classifier.py
```

### BioCLIP Classification

Classify animal crops using BioCLIP V1:

```bash
python bioclip_classifier.py
```

### Model Comparison

Compare the latest stored predictions from both models:

```bash
python compare_classifiers.py
```

Compare predictions from a specific processing run:

```bash
python compare_classifiers.py --run-id YOUR_RUN_ID
```

The comparison module retrieves existing predictions
from SQLite without executing the AI models again.

The complete pipeline assigns a shared run identifier
to both classifiers. Independent classifier executions
generate separate run identifiers.


[Back to README](../README.md)