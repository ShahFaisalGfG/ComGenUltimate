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

# Installation

## Linux Installation

```bash
# Install system dependencies
sudo apt update
sudo apt install python3-dev ocl-icd-libopencl1

# For NVIDIA GPUs:
sudo apt install nvidia-opencl-dev

# For AMD GPUs:
sudo apt install opencl-headers

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Run application
python3 src/comb_gen_ultimate.py
```

## macOS Installation

```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install system dependencies
brew install python@3.11

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# For MPS acceleration (Apple Silicon only)
pip install --pre torch --index-url https://download.pytorch.org/whl/nightly/cpu

# Run application
python src/comb_gen_ultimate.py
```
# GPU Acceleration Setup

## For NVIDIA GPUs (CUDA)

```bash
pip install torch --index-url https://download.pytorch.org/whl/cu121
```

## For AMD/Intel GPUs (OpenCL)

Ensure you have the latest drivers installed. No additional Python installation is needed beyond requirements.txt.

## For Apple Silicon (MPS)

```bash
pip install --pre torch --index-url https://download.pytorch.org/whl/nightly/cpu
```

# Building Executables
## Windows Executable (.exe)

```cmd
# Install PyInstaller
pip install pyinstaller

# Build executable
packaging\windows\build_exe.bat

# The executable will be in 'dist' folder
```

## Linux Package (.deb)

```bash
# Install packaging tools
sudo apt install dpkg-dev

# Make build script executable
chmod +x packaging/linux/build_deb.sh

# Build package
./packaging/linux/build_deb.sh

# Install the package
sudo dpkg -i dist/combgenultimate_1.0-1_amd64.deb

# Run after installation
comb_gen_ultimate
```
# Usage

1. Enter character set (e.g., abc123, ABCdef123!@#)
2. Set combination length (1-10 characters)
3. Specify chunk size (default: 1,000,000 combinations per file)
4. Choose output filename prefix (optional)
5. Select acceleration device:
   - CPU: Standard processing
   - CUDA: NVIDIA GPUs
   - MPS: Apple Silicon
   - OpenCL: AMD/Intel GPUs
6. Click "Start Generation" 🚀

![UI Explanation](https://ui_explanation.png)
> Note: Add annotated screenshot here

## Presets System

Create JSON configuration files to save and load common settings:

```json
{
    "charset": "abc123",
    "length": 6,
    "chunk_size": 5000000,
    "prefix": "my_project_combinations"
}
### To use presets:

1. Create a JSON file with the structure above
2. Drag and drop the file onto the application window
3. Configuration will load automatically
4. Click "Start Generation" to begin

## Command Line Interface

You can launch the application with a preset:

```bash
python src/comb_gen_ultimate.py --preset path/to/preset.json
```
# Performance Tips

## Chunk Size Selection
- GPU: 1-10 million
- CPU: 100,000-1 million

## Character Set Optimization
- Use smaller character sets for longer lengths
- Avoid duplicate characters

## Storage Considerations
- 100 million 6-character combinations ≈ 700MB compressed
- Ensure sufficient disk space before starting large generations

# Troubleshooting

## Common Issues

### OpenCL not detected:
- Install vendor-specific OpenCL drivers
- Check with clinfo command (Linux)

### CUDA out of memory:
- Reduce chunk size
- Close other GPU-intensive applications

### Generation too slow:
- Try different acceleration method
- Increase chunk size (reduces file I/O overhead)
- Use smaller character sets

## Log Files
Check the automatically generated `combinations_<timestamp>.log` file for detailed error information.


# License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
