#!/bin/bash

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$SCRIPT_DIR/../.."
SRC_DIR="$PROJECT_DIR/src"
DIST_DIR="$PROJECT_DIR/dist"
PACKAGE_DIR="$DIST_DIR/combgenultimate"

echo "Installing build dependencies..."
sudo apt update
sudo apt install -y python3-dev python3-pip python3-venv dh-python dpkg-dev

echo "Creating package structure..."
mkdir -p "$PACKAGE_DIR/DEBIAN"
mkdir -p "$PACKAGE_DIR/usr/bin"
mkdir -p "$PACKAGE_DIR/usr/share/applications"
mkdir -p "$PACKAGE_DIR/usr/share/icons/hicolor/256x256/apps"

echo "Installing application dependencies..."
pip3 install pyqt6 pyopencl torch

echo "Copying application files..."
cp "$SRC_DIR/comb_gen_ultimate.py" "$PACKAGE_DIR/usr/bin/comb_gen_ultimate"
chmod +x "$PACKAGE_DIR/usr/bin/comb_gen_ultimate"

echo "Creating desktop entry..."
cat > "$PACKAGE_DIR/usr/share/applications/combgenultimate.desktop" <<EOF
[Desktop Entry]
Name=Combination Generator Ultimate
Exec=comb_gen_ultimate
Icon=/usr/share/icons/hicolor/256x256/apps/combgenultimate.png
Terminal=false
Type=Application
Categories=Utility;
EOF

echo "Creating control file..."
cat > "$PACKAGE_DIR/DEBIAN/control" <<EOF
Package: combgenultimate
Version: 1.0-1
Section: utils
Priority: optional
Architecture: amd64
Depends: python3, python3-pyqt6, python3-pyopencl, ocl-icd-libopencl1
Maintainer: Your Name <your.email@example.com>
Description: Combination Generator with GPU acceleration
 A powerful tool to generate character combinations using CPU/GPU
EOF

echo "Building package..."
dpkg-deb --build "$PACKAGE_DIR" "$DIST_DIR/combgenultimate_1.0-1_amd64.deb"

echo "Cleaning up..."
rm -rf "$PACKAGE_DIR"

echo "Done! Package created: $DIST_DIR/combgenultimate_1.0-1_amd64.deb"