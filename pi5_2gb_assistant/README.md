# Raspberry Pi 5 (2 GB RAM) - Smart Vision Assistant Deployment Package

This folder contains **all the necessary files** to run the Smart Vision Assistant on a **Raspberry Pi 5 with 2 GB RAM**. All Windows-only binaries, web simulator files, and heavy PyTorch model weights have been excluded, leaving a lean, production-ready package (~64 MB total).

---

## 1. Hardware Pinout & Wiring

| Component | Pin / Connection | Raspberry Pi 5 Physical Pin |
| :--- | :--- | :--- |
| **HC-SR04 VCC** | 5V Power | Pin 2 or Pin 4 (5V) |
| **HC-SR04 GND** | Ground | Pin 6 (GND) |
| **HC-SR04 Trigger** | GPIO 23 | Pin 16 (GPIO 23) |
| **HC-SR04 Echo** | **Voltage Divider** (1kΩ + 2kΩ) -> GPIO 24 | Pin 18 (GPIO 24) *(Crucial: Converts 5V logic to safe 3.3V)* |
| **Tactile Push Button** | Terminal 1 -> GPIO 17<br>Terminal 2 -> Ground | Pin 11 (GPIO 17)<br>Pin 9 (GND) |
| **Active Alert Buzzer** | Positive (`+`) -> GPIO 27<br>Negative (`-`) -> Ground | Pin 13 (GPIO 27)<br>Pin 14 (GND) *(side-by-side pins)* |
| **Camera** | USB Webcam or Pi Camera Module 3 | USB 2.0/3.0 port or CAM/DISP port |
| **Audio Headset / Speaker** | Bluetooth (PipeWire `pw-play`) / USB / 3.5mm | Low-latency audio for `espeak-ng` (`125 wpm`) |

### Hardware Wiring Diagram

```mermaid
graph TD
    subgraph Pi5 ["Raspberry Pi 5 (2 GB RAM)"]
        CAM_PORT["USB / CSI Port"]
        BT_AUDIO["Bluetooth / PipeWire (pw-play)"]
        subgraph Header ["40-Pin GPIO Header"]
            P2["Pin 2/4: 5V"]
            P6["Pin 6: GND"]
            P9["Pin 9: GND"]
            P11["Pin 11: GPIO 17 (Button)"]
            P13["Pin 13: GPIO 27 (Buzzer +)"]
            P14["Pin 14: GND (Buzzer -)"]
            P16["Pin 16: GPIO 23 (TRIG)"]
            P18["Pin 18: GPIO 24 (ECHO 3.3V)"]
        end
    end

    subgraph Sonar ["HC-SR04 Ultrasonic"]
        VCC["VCC (5V)"]
        GND_S["GND"]
        TRIG["TRIG"]
        ECHO["ECHO (5V)"]
    end

    subgraph Divider ["Voltage Divider (5V -> 3.33V)"]
        R1["R1: 1kΩ"]
        R2["R2: 2kΩ"]
    end

    BTN["Tactile Push Button"]
    BZ["Active Alert Buzzer"]
    CAM["USB Webcam / Pi Cam"]
    HP["Bluetooth Headset"]

    CAM --> CAM_PORT
    BT_AUDIO --> HP
    P2 --> VCC
    P6 --- GND_S
    P16 --> TRIG
    ECHO --> R1 --> P18
    P18 --> R2 --- P6
    P11 --> BTN --- P9
    P13 --> BZ --- P14
```

### Detection, Distance Fusion & Sequential Voice Flow

```mermaid
flowchart TD
    FRAME["Camera Frame (640x480 -> 320x320)"] --> YOLO["YOLOv8 ONNX (--conf 0.35)"]
    YOLO --> ZONES["Edge-Aware 9-Zone Partition<br/>(Overhead / Chest / Ground × Left / Center / Right)"]
    SONAR["HC-SR04 (lgpio IRQ, 32ms timeout,<br/>CLEAR_OPEN isolation, window=3)"] --> FUSE["Distance Fusion"]
    ZONES --> FUSE
    FUSE -->|"Center & valid sonar (<2.95m)"| EXACT["Exact Sonar Distance<br/>(cm under 1m, m above)"]
    FUSE -->|"Off-center / sonar open / wall mismatch"| VISUAL["Pinhole Visual Fallback<br/>('about X meters')"]
    EXACT --> QUEUE["Sequential Alert Manager<br/>(1 object at a time, priority sorted)"]
    VISUAL --> QUEUE
    QUEUE --> TTS["espeak-ng (-s125 -g 8 -p48)<br/>-> /dev/shm WAV -> pw-play"]
    SONAR --> BUZZER["HardwareBuzzer (GPIO 27)<br/>CRITICAL <0.5m | WARNING 0.5–1.0m | CHIRP"]
```

---

## 2. How to Transfer ("Dump") This Folder to Raspberry Pi 5

Choose any of the following methods to transfer the `pi5_2gb_assistant` folder to your Raspberry Pi:

### Method A: Via USB Flash Drive (Easiest)
1. Copy the `pi5_2gb_assistant` folder onto a USB flash drive.
2. Insert the USB drive into your Raspberry Pi 5.
3. Open a terminal on the Pi and copy it to your home directory:
   ```bash
   cp -r /media/$USER/*/"pi5_2gb_assistant" ~/"pi5_2gb_assistant"
   cd ~/"pi5_2gb_assistant"
   ```

### Method B: Via SCP / Network Transfer (From PC PowerShell or Terminal)
From your PC terminal, run (replace `pi` and `raspberrypi.local` with your Pi username and IP address):
```bash
scp -r "c:\Users\suhas\Desktop\test\ai-object-detection-main\pi5_2gb_assistant" pi@raspberrypi.local:/home/pi/
```
Then SSH into the Pi:
```bash
ssh pi@raspberrypi.local
cd ~/pi5_2gb_assistant
```

### Method C: Headless Laptop-Only Setup (No Monitor, Keyboard, or Mouse for Pi)
If you only have the Pi board, charger, and a laptop:
1. Flash your MicroSD card using **Raspberry Pi Imager** on your laptop.
2. In **Edit Settings**: set hostname to `raspberrypi`, set user to `pi`, enter your Wi-Fi name & password, and in **Services** check **Enable SSH**.
3. Insert SD card into Pi, plug in the USB-C charger, and wait 60 seconds.
4. On Windows laptop PowerShell, connect via:
   ```powershell
   ssh pi@raspberrypi.local
   ```
5. In a second PowerShell window, upload the package:
   ```powershell
   scp -r "c:\Users\suhas\Desktop\test\ai-object-detection-main\pi5_2gb_assistant" pi@raspberrypi.local:/home/pi/
   ```
6. Switch back to your SSH window to run setup!

---

## 3. One-Click Setup on Raspberry Pi 5

Once inside the folder on your Pi, run the automated setup script:

```bash
chmod +x *.sh test_rpi_hardware.py smart_assistant.py
sudo ./setup_rpi.sh
```

### What `setup_rpi.sh` Automatically Configures:
1. **2GB Swap Protection**: Detects 2GB RAM and automatically configures a 2048 MB swapfile. This prevents the Linux Out-Of-Memory (OOM) killer from terminating the assistant during peak memory spikes.
2. **Swappiness Tuning**: Sets `vm.swappiness = 15` so the SD card / NVMe drive isn't thrashed and swap is only used for overflow protection.
3. **Pre-compiled APT Packages**: Installs `python3-opencv`, `python3-numpy`, `python3-gpiozero`, `python3-psutil`, and `espeak-ng` from Debian repositories. This avoids building massive C++ wheels in RAM.
4. **Hardware Permissions**: Adds your user to `video`, `audio`, and `gpio` groups.
5. **Systemd Auto-Start Service**: Configures `/etc/systemd/system/smart_assistant.service` with a `MemoryMax=1.6G` ceiling and `MALLOC_ARENA_MAX=2` to ensure wearable bootup reliability.

---

## 4. Run Hardware & Memory Diagnostics

Before launching, verify all sensors, memory limits, and the AI model:

```bash
python3 test_rpi_hardware.py
```

This diagnostic script tests:
* **System & RAM Diagnostics**: Verifies physical RAM, swap space, and memory headroom.
* **AI Model Verification**: Benchmarks model loading time and RAM delta (~120 MB RAM footprint).
* **Approach Tracking Radar**: Simulates expanding bounding boxes to verify hazard warnings.
* **Voice Output**: Tests `espeak-ng` text-to-speech audio (`bash test_voice.sh`).
* **Sonar Accuracy**: Tests HC-SR04 ultrasonic sensor (`bash test_sonar.sh`).
* **Alert Buzzer**: Tests GPIO 27 buzzer chirp, warning pulses, and critical alarm (`bash test_buzzer.sh`).
* **Camera Capture**: Tests V4L2 video feed.
* **GPIO Sensors**: Reads distance from HC-SR04 and button state on GPIO 17.

---

## 5. Starting the Assistant

### Option 1: Standard Assistive Mode (Recommended)
Uses the 92-class Assistive Vision model tuned for blind navigation, indoor obstacles, and approaching hazards:
```bash
./run_rpi.sh
```

### Option 2: Ultra-Lightweight Mode (Lowest RAM Footprint)
Uses the standard 80 COCO-class YOLOv8n base model (total process RAM usage: ~65 MB):
```bash
./run_rpi.sh --ultra-light
```

### Option 3: Wearable / Headless Mode
Runs without requiring an attached HDMI monitor or desktop window (saves ~500 MB of RAM):
```bash
python3 smart_assistant.py --headless --resolution 320 --conf 0.35 --voice-speed 125
```
* Optional flags: `--voice-speed <wpm>` (default `125`), `--conf <threshold>` (default `0.35`), `--buzzer-pin <gpio>` (default `27`), `--no-buzzer`, `--no-sonar`.

### Changing the Bluetooth Headset
Pair/trust/connect the new device via `bluetoothctl`, then update `BT_MAC` and the sink name in `start_assistant_on_boot.sh`:
```bash
bluetoothctl --timeout 10 scan on
bluetoothctl pair NEW_MAC && bluetoothctl trust NEW_MAC && bluetoothctl connect NEW_MAC
sed -i 's/54:1D:46:8B:E1:21/NEW_MAC/g' ~/pi5_2gb_assistant/start_assistant_on_boot.sh
sed -i 's/HTWS006/NEW_NAME/g' ~/pi5_2gb_assistant/start_assistant_on_boot.sh
```

---

## 6. Real-Time Memory & Health Monitoring

To check live RAM, swap, temperature, and assistant process memory on your 2GB Pi at any time:

```bash
./check_pi_memory.sh
```

---

## 7. Managing the Background Boot Service

If enabled during setup, the assistant will automatically speak and start whenever the Pi powers on.

```bash
sudo systemctl start smart_assistant.service    # Start background service
sudo systemctl stop smart_assistant.service     # Stop background service
sudo systemctl restart smart_assistant.service  # Restart service
sudo systemctl status smart_assistant.service   # View real-time service logs
```

---

## 8. Summary of 2GB RAM Optimizations

* **320x320 Input Resolution**: Keeps DNN activation buffers under 60 MB while maintaining ~18–24 FPS on the Pi 5 Cortex-A76 CPU.
* **V4L2 Single-Frame Buffer**: `CAP_PROP_BUFFERSIZE = 1` eliminates frame backlogs and prevents memory leaks.
* **Glibc Arena Limiting**: `MALLOC_ARENA_MAX = 2` prevents glibc heap fragmentation from multi-threaded OpenCV DNN operations.
* **Explicit Garbage Collection**: `gc.collect()` runs after model loading and periodically in the main loop.
* **Headless Auto-Detection**: Automatically runs headless when no graphical desktop is detected, saving ~500 MB of system RAM.
