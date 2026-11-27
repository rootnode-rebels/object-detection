#!/bin/bash
export XDG_RUNTIME_DIR=/run/user/1000
export PULSE_SERVER=unix:/run/user/1000/pulse/native

echo "[BOOT] Starting Smart Assistant Boot Sequence..."

# 1. Wait until the USB camera (/dev/video0) is detected
echo "[BOOT] Waiting for USB camera (/dev/video0)..."
for i in {1..15}; do
    if [ -e /dev/video0 ]; then
        echo "[BOOT] Camera /dev/video0 ready!"
        break
    fi
    sleep 1
done

# 2. Wait until the PipeWire audio socket is ready
echo "[BOOT] Waiting for PipeWire audio daemon..."
for i in {1..15}; do
    if [ -S /run/user/1000/pipewire-0 ]; then
        echo "[BOOT] PipeWire audio socket ready!"
        break
    fi
    sleep 1
done

# 3. Actively connect to HTWS006 Bluetooth earphones
BT_MAC="54:1D:46:8B:E1:21"
echo "[BOOT] Connecting to Bluetooth headset ($BT_MAC)..."
for i in {1..10}; do
    bluetoothctl connect "$BT_MAC" >/dev/null 2>&1
    if bluetoothctl info "$BT_MAC" 2>/dev/null | grep -q "Connected: yes"; then
        echo "[BOOT] Bluetooth headset connected successfully!"
        break
    fi
    sleep 2
done

# 4. Set headset as default PipeWire audio sink
sleep 2
SINK_ID=$(wpctl status 2>/dev/null | grep -E "HTWS006|bluez_output" | grep -o -E "[0-9]+" | head -n 1)
if [ -n "$SINK_ID" ]; then
    wpctl set-default "$SINK_ID" >/dev/null 2>&1
    wpctl set-volume "$SINK_ID" 85% >/dev/null 2>&1
    echo "[BOOT] Audio routed to sink ID $SINK_ID"
fi

# 5. Launch the Smart Vision Assistant!
echo "[BOOT] Launching Smart Assistant..."
exec /usr/bin/python3 /home/pi/pi5_2gb_assistant/smart_assistant.py --headless --resolution 320
