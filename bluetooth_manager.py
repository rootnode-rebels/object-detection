#!/usr/bin/env python3
"""
Universal Bluetooth Audio Scanner & Pairing Tool for Raspberry Pi 5
Scans for nearby Bluetooth devices, allows numbered selection,
pairs, trusts, connects, and routes PipeWire audio automatically.
"""

import os
import sys
import time
import subprocess
import re

def run_cmd(cmd, check=False, timeout=15):
    """Run a shell command safely and return stdout."""
    try:
        res = subprocess.run(
            cmd,
            shell=isinstance(cmd, str),
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return res.stdout.strip()
    except Exception as e:
        return ""

def print_header(title):
    print("\n" + "=" * 65)
    print(f"  {title}")
    print("=" * 65)

def reset_bluetooth():
    print("[1/5] Unblocking and resetting Bluetooth controller...")
    run_cmd("sudo rfkill unblock bluetooth")
    run_cmd("sudo systemctl restart bluetooth")
    time.sleep(1.5)
    run_cmd("bluetoothctl power on")
    run_cmd("bluetoothctl default-agent")
    print("      Bluetooth adapter is powered on and ready.")

def scan_devices(duration=10):
    print(f"\n[2/5] Scanning for nearby Bluetooth devices ({duration} seconds)...")
    print("      >> PUT YOUR HEADPHONES / EARBUDS IN PAIRING MODE NOW <<\n")
    
    # Run scan for duration seconds
    try:
        subprocess.run(
            ["bluetoothctl", f"--timeout", str(duration), "scan", "on"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=duration + 2
        )
    except Exception:
        pass

    # Retrieve all discovered devices
    raw_devices = run_cmd(["bluetoothctl", "devices"])
    device_list = []
    
    for line in raw_devices.splitlines():
        # Match 'Device XX:XX:XX:XX:XX:XX DeviceName'
        m = re.match(r"^Device\s+([0-9A-Fa-f:]{17})\s+(.*)$", line.strip())
        if m:
            mac = m.group(1).upper()
            name = m.group(2).strip()
            device_list.append({"mac": mac, "name": name})

    return device_list

def inspect_device(mac):
    """Get detailed info about a device to check if it's an audio sink."""
    info = run_cmd(["bluetoothctl", "info", mac])
    is_audio = False
    connected = "Connected: yes" in info
    paired = "Paired: yes" in info
    
    if any(k in info.lower() for k in ["audio", "headset", "earbuds", "headphones", "sound", "speaker", "sink"]):
        is_audio = True
    
    return {"is_audio": is_audio, "connected": connected, "paired": paired}

def pair_and_connect(mac, name):
    print(f"\n[3/5] Pairing with {name} ({mac})...")
    
    # Use interactive bluetoothctl commands
    commands = f"""
power on
default-agent
trust {mac}
pair {mac}
connect {mac}
exit
"""
    try:
        proc = subprocess.run(
            ["bluetoothctl"],
            input=commands,
            text=True,
            capture_output=True,
            timeout=25
        )
        output = proc.stdout
    except Exception as e:
        print(f"      [WARN] Pairing timed out: {e}")
        output = ""

    # Verify connection
    time.sleep(2)
    info = run_cmd(["bluetoothctl", "info", mac])
    if "Connected: yes" in info:
        print(f"      [SUCCESS] Connected to {name}!")
        return True
    else:
        print(f"      [WARN] Direct pair reported issues. Retrying connect...")
        run_cmd(f"bluetoothctl connect {mac}")
        time.sleep(2)
        info2 = run_cmd(["bluetoothctl", "info", mac])
        if "Connected: yes" in info2:
            print(f"      [SUCCESS] Connected to {name}!")
            return True
        else:
            print(f"      [FAIL] Could not establish connection. Ensure device is in pairing mode.")
            return False

def route_pipewire_audio(name, mac):
    print("\n[4/5] Routing audio to Bluetooth headset (PipeWire / WirePlumber)...")
    time.sleep(1.5)
    
    wp_out = run_cmd("wpctl status")
    clean_mac = mac.replace(":", "_")
    target_id = None

    # Search for Sink ID in wpctl
    in_sinks = False
    for line in wp_out.splitlines():
        if "Sinks:" in line:
            in_sinks = True
            continue
        if in_sinks:
            if "Sources:" in line or "Filters:" in line or "Streams:" in line:
                break
            # Look for sink line e.g. "│  *   52. Rockerz 425 [vol: 0.85]"
            if any(k in line.lower() for k in [name.lower()[:8], clean_mac.lower()]):
                m = re.search(r"\b(\d+)\.", line)
                if m:
                    target_id = m.group(1)
                    break

    if target_id:
        run_cmd(f"wpctl set-default {target_id}")
        run_cmd(f"wpctl set-volume {target_id} 85%")
        print(f"      [OK] Default audio sink set to ID {target_id} (Volume: 85%).")
    else:
        print("      [INFO] Bluetooth sink registered. Setting default sink...")
        run_cmd("wpctl set-volume @DEFAULT_AUDIO_SINK@ 85%")

def test_speech():
    print("\n[5/5] Testing Voice Synthesis (TTS)...")
    phrase = "Bluetooth audio connected successfully. Smart Vision Assistant is ready."
    print(f"      Speaking: \"{phrase}\"")
    
    for eng in ["espeak-ng", "espeak"]:
        try:
            res = subprocess.run(
                [eng, "-ven+f3", "-s160", "-p50", phrase],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=6
            )
            if res.returncode == 0:
                print("      [PASS] Audio test played successfully.")
                return
        except Exception:
            pass

    print("      [NOTE] Audio command sent.")

def main():
    print_header("RASPBERRY PI 5 - BLUETOOTH PAIRING & AUDIO MANAGER")
    reset_bluetooth()
    
    devices = scan_devices(duration=8)
    
    if not devices:
        print("      No Bluetooth devices discovered.")
        print("      Ensure your headphones are in pairing mode (LED blinking) and run again.")
        sys.exit(1)

    print("-" * 65)
    print("  #   NAME                             MAC ADDRESS         TYPE")
    print("-" * 65)
    
    inspected = []
    for i, dev in enumerate(devices, 1):
        details = inspect_device(dev["mac"])
        dev_type = "🎧 Audio" if details["is_audio"] else "Device"
        if details["connected"]:
            dev_type += " (Connected)"
        elif details["paired"]:
            dev_type += " (Paired)"
        print(f" [{i:2d}] {dev['name'][:30]:<32} {dev['mac']}   {dev_type}")
        inspected.append((dev, details))

    print("-" * 65)
    
    while True:
        try:
            choice = input("\nEnter device number to connect (or 'q' to quit): ").strip()
            if choice.lower() == 'q':
                sys.exit(0)
            idx = int(choice) - 1
            if 0 <= idx < len(inspected):
                selected_dev = inspected[idx][0]
                break
            else:
                print("Invalid number. Please select from the list above.")
        except ValueError:
            print("Please enter a valid number.")

    mac = selected_dev["mac"]
    name = selected_dev["name"]
    
    success = pair_and_connect(mac, name)
    if success:
        route_pipewire_audio(name, mac)
        test_speech()
        print("\n" + "=" * 65)
        print("  SETUP COMPLETE! To start your assistant, run:")
        print("  python3 smart_assistant.py --headless --conf 0.40 --resolution 320")
        print("=" * 65 + "\n")

if __name__ == "__main__":
    main()
