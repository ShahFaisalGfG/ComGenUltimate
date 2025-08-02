import os
import sys
import json
import math
import time
import gzip
import pyopencl as cl
import multiprocessing as mp
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QSpinBox, QPushButton, QFileDialog, QTextEdit, QMessageBox, QComboBox, QCheckBox, QProgressBar
)
from PyQt6.QtGui import QPalette, QColor, QFont, QDragEnterEvent, QDropEvent, QTextCursor

try:
    import torch
    torch_available = True
except ImportError:
    torch_available = False

def convert_bytes(num):
    for unit in ['bytes', 'KB', 'MB', 'GB', 'TB']:
        if num < 1024.0:
            return f"{num:.2f} {unit}"
        num /= 1024.0

def detect_opencl_devices():
    devices = []
    try:
        for platform in cl.get_platforms():
            for device in platform.get_devices():
                devices.append((platform.name, device.name))
    except:
        pass
    return devices

def generate_combinations_opencl(charset, length, start, end):
    platform = cl.get_platforms()[0]
    device = platform.get_devices()[0]
    ctx = cl.Context([device])
    queue = cl.CommandQueue(ctx)

    charset_bytes = charset.encode('utf-8')
    charset_len = len(charset)
    count = end - start

    charset_buf = cl.Buffer(ctx, cl.mem_flags.READ_ONLY | cl.mem_flags.COPY_HOST_PTR, hostbuf=charset_bytes)
    output_buf = cl.Buffer(ctx, cl.mem_flags.WRITE_ONLY, count * length)

    kernel_code = """
    __kernel void generate_combinations(
        __global const char* charset,
        int charset_len,
        int comb_len,
        ulong start_index,
        __global char* output
    ) {
        ulong i = get_global_id(0) + start_index;
        int offset = get_global_id(0) * comb_len;
        for (int j = comb_len - 1; j >= 0; --j) {
            output[offset + j] = charset[i % charset_len];
            i = i / charset_len;
        }
    }
    """

    prg = cl.Program(ctx, kernel_code).build()
    prg.generate_combinations(
        queue, (count,), None,
        charset_buf,
        cl.cltypes.int(charset_len),
        cl.cltypes.int(length),
        cl.cltypes.ulong(start),
        output_buf
    )

    result = bytearray(count * length)
    cl.enqueue_copy(queue, result, output_buf)
    return [result[i:i+length].decode() for i in range(0, len(result), length)]

def generate_combinations(charset, length, start, end):
    total = len(charset) ** length
    result = []
    for i in range(start, end):
        val = i
        combo = []
        for _ in range(length):
            combo.append(charset[val % len(charset)])
            val //= len(charset)
        result.append(''.join(reversed(combo)))
    return result

def generate_combinations_gpu(charset, length, start, end):
    if not torch_available:
        raise EnvironmentError("PyTorch is not available")

    device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    if device == "cpu":
        raise EnvironmentError("No compatible GPU backend found")

    charset_tensor = torch.tensor([ord(c) for c in charset], device=device)
    base = len(charset)
    count = end - start
    indices = torch.arange(start, end, device=device)
    result = torch.empty((count, length), dtype=torch.long, device=device)

    for i in range(length - 1, -1, -1):
        result[:, i] = indices % base
        indices //= base

    result = charset_tensor[result]
    return [bytes(row.tolist()).decode() for row in result]

def save_combinations_to_file(combinations, filename):
    with gzip.open(filename, 'wt', encoding='utf-8') as f:
        for combo in combinations:
            f.write(combo + '\n')

def save_preset(config, filename):
    with open(filename, 'w') as f:
        json.dump(config, f)

def load_preset(filename):
    with open(filename, 'r') as f:
        return json.load(f)

class GeneratorThread(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal()
    chunk_log = pyqtSignal(str)

    def __init__(self, charset, length, chunk_size, device_type, device_index, filename_prefix=""):
        super().__init__()
        self.charset = charset
        self.length = length
        self.chunk_size = chunk_size
        self.device_type = device_type
        self.device_index = device_index
        self.filename_prefix = filename_prefix or f"combinations_{int(time.time())}"
        self._cancelled = False

    def run(self):
        total = len(self.charset) ** self.length
        start = 0
        resume_file = f"{self.filename_prefix}.resume.json"
        completed_chunks = set()

        if os.path.exists(resume_file):
            with open(resume_file, 'r') as f:
                resume_data = json.load(f)
                completed_chunks = set(resume_data.get("completed_chunks", []))

        while start < total:
            if self._cancelled:
                break
            end = min(start + self.chunk_size, total)
            chunk_key = f"{start}_{end}"
            filename = f"{self.filename_prefix}_{start}_{end}.txt.gz"

            if chunk_key in completed_chunks:
                start = end
                continue

            self.chunk_log.emit(f"📦 Generating chunk: {start} to {end} → {filename}")
            try:
                if self.device_type == "CUDA" and torch_available and torch.cuda.is_available():
                    combinations = generate_combinations_gpu(self.charset, self.length, start, end)
                elif self.device_type == "MPS" and torch_available and torch.backends.mps.is_available():
                    combinations = generate_combinations_gpu(self.charset, self.length, start, end)
                elif self.device_type == "OpenCL":
                    combinations = generate_combinations_opencl(self.charset, self.length, start, end)
                else:
                    combinations = generate_combinations(self.charset, self.length, start, end)
            except Exception as e:
                self.chunk_log.emit(f"⚠️ Error: {e}\nFalling back to CPU...")
                combinations = generate_combinations(self.charset, self.length, start, end)

            save_combinations_to_file(combinations, filename)
            completed_chunks.add(chunk_key)
            with open(resume_file, 'w') as f:
                json.dump({"completed_chunks": list(completed_chunks)}, f)

            self.progress.emit(int(end / total * 100))
            start = end

        self.finished.emit()

    def cancel(self):
        self._cancelled = True

class GeneratorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🔡 Combination Generator")
        self.setAcceptDrops(True)

        self.thread = None
        self.initUI()
        self.setMinimumWidth(500)

    def initUI(self):
        central = QWidget()
        self.setCentralWidget(central)
        self.layout = QVBoxLayout(central)

        self.charset_input = QLineEdit("abc123")
        self.length_input = QSpinBox()
        self.length_input.setRange(1, 10)
        self.chunk_size_input = QSpinBox()
        self.chunk_size_input.setMaximum(10**9)
        self.chunk_size_input.setValue(1000000)
        self.prefix_input = QLineEdit()

        self.gpu_select = QComboBox()
        self.gpu_select.addItem("CPU")
        if torch_available and torch.cuda.is_available():
            self.gpu_select.addItem("CUDA")
        if torch_available and torch.backends.mps.is_available():
            self.gpu_select.addItem("MPS")
        for platform, name in detect_opencl_devices():
            self.gpu_select.addItem(f"OpenCL: {name}")

        self.layout.addWidget(QLabel("Character Set:"))
        self.layout.addWidget(self.charset_input)
        self.layout.addWidget(QLabel("Combination Length:"))
        self.layout.addWidget(self.length_input)
        self.layout.addWidget(QLabel("Chunk Size:"))
        self.layout.addWidget(self.chunk_size_input)
        self.layout.addWidget(QLabel("Filename Prefix:"))
        self.layout.addWidget(self.prefix_input)
        self.layout.addWidget(QLabel("Device:"))
        self.layout.addWidget(self.gpu_select)

        self.start_btn = QPushButton("🚀 Start Generation")
        self.start_btn.clicked.connect(self.start_generation)
        self.cancel_btn = QPushButton("❌ Cancel")
        self.cancel_btn.clicked.connect(self.cancel_generation)
        self.cancel_btn.setEnabled(False)
        self.save_log_btn = QPushButton("💾 Save Log")
        self.save_log_btn.clicked.connect(self.save_log)

        self.layout.addWidget(self.start_btn)
        self.layout.addWidget(self.cancel_btn)
        self.layout.addWidget(self.save_log_btn)

        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.layout.addWidget(QLabel("📜 Log Output:"))
        self.layout.addWidget(self.log_output)

    def start_generation(self):
        charset = self.charset_input.text()
        if not charset:
            QMessageBox.warning(self, "Input Error", "Character set cannot be empty.")
            return
        length = self.length_input.value()
        chunk_size = self.chunk_size_input.value()
        prefix = self.prefix_input.text().strip()
        device_type = self.gpu_select.currentText().split(":")[0]
        device_index = self.gpu_select.currentIndex()

        total_combinations = len(charset) ** length
        est_size = total_combinations * (length + 1)
        self.log_output.append(f"📦 Estimated Output Size: {convert_bytes(est_size)}")

        self.thread = GeneratorThread(charset, length, chunk_size, device_type, device_index, prefix)
        self.thread.chunk_log.connect(self.log_output_append)
        self.thread.progress.connect(lambda val: self.log_output_append(f"✅ Progress: {val}%"))
        self.thread.finished.connect(lambda: self.log_output_append("🎉 Generation Complete!"))
        self.thread.finished.connect(self.reset_buttons)

        self.start_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.thread.start()

    def cancel_generation(self):
        if self.thread and self.thread.isRunning():
            self.thread.cancel()
            self.log_output_append("⏹️ Cancel requested.")

    def reset_buttons(self):
        self.start_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)

    def log_output_append(self, text):
        self.log_output.append(text)
        self.log_output.moveCursor(QTextCursor.MoveOperation.End)

    def save_log(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save Log", filter="Text Files (*.txt)")
        if path:
            with open(path, 'w') as f:
                f.write(self.log_output.toPlainText())

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path.endswith(".json"):
                self.load_preset_file(path)

    def load_preset_file(self, path):
        try:
            config = load_preset(path)
            self.charset_input.setText(config.get("charset", ""))
            self.length_input.setValue(config.get("length", 1))
            self.chunk_size_input.setValue(config.get("chunk_size", 1000000))
            self.prefix_input.setText(config.get("prefix", ""))
            self.log_output_append(f"✅ Loaded preset: {path}")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to load preset:\n{str(e)}")

if __name__ == '__main__':
    mp.freeze_support()
    app = QApplication(sys.argv)
    window = GeneratorApp()
    window.show()
    sys.exit(app.exec())