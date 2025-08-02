# Combination Generator Ultimate

![Combination Generator Screenshot](screenshot.png) *(Note: Add actual screenshot later)*

A powerful cross-platform tool for generating character combinations with multi-device acceleration support (CPU, CUDA, MPS, OpenCL). Perfect for security researchers, penetration testers, and data scientists who need to generate large sets of combinations efficiently.

## Features
- ⚡ **Multi-device acceleration** - Utilize CPU, CUDA (NVIDIA), MPS (Apple Silicon), or OpenCL
- 🚀 **High-performance generation** - Process millions of combinations per second
- ⏯️ **Resume capability** - Continue interrupted generation sessions
- 📁 **Drag-and-drop presets** - Quickly load configuration profiles
- 📊 **Real-time progress tracking** - Monitor generation status
- 💾 **Efficient storage** - Save results in compressed gzip files
- 🖥️ **Cross-platform** - Runs on Windows, Linux, and macOS

## System Requirements
- Python 3.7 or higher
- 4GB RAM minimum (8GB+ recommended for large generations)
- GPU with appropriate drivers (for hardware acceleration)
- 500MB disk space (plus space for generated files)

## Installation

### Windows
```cmd
# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run application
python src\comb_gen_ultimate.py