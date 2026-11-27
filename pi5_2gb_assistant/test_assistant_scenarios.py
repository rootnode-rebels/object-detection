import time
from smart_assistant import AssistiveAlertManager

manager = AssistiveAlertManager(persistent_cooldown=25.0, change_debounce=1.2, clear_delay=2.0)

print("--- Test 1: First obstacle detection ---")
det_person = [{
    'class': 'person',
    'confidence': 0.65,
    'box': [100, 100, 200, 400],
    'direction': 'directly ahead',
    'zone': 'middle-center',
    'is_approaching': False
}]
s, a, r = manager.evaluate(det_person, 2.5, False)
print(f"Frame 1 (new candidate): speak={s}")
time.sleep(1.3)
s, a, r = manager.evaluate(det_person, 2.5, False)
print(f"Frame 2 (after 1.3s debounce): speak={s}, reason={r}, msg=\"{a}\"")

print("\n--- Test 2: Repeating frames (same scene for 5 seconds) ---")
repeat_count = 0
for i in range(10):
    time.sleep(0.3)
    s, a, r = manager.evaluate(det_person, 2.5, False)
    if s:
        repeat_count += 1
print(f"Repeats during static period: {repeat_count} (Expected: 0)")

print("\n--- Test 3: Tactile Button Press ---")
s, a, r = manager.evaluate(det_person, 2.5, True)
print(f"Button press: speak={s}, reason={r}")

print("\n--- Test 4: Path clear confirmation ---")
s, a, r = manager.evaluate([], 3.0, False)
print(f"Frame 1 clear: speak={s} (waiting for confirmation)")
time.sleep(2.1)
s, a, r = manager.evaluate([], 3.0, False)
print(f"Frame 2 clear (after 2.1s): speak={s}, reason={r}, msg=\"{a}\"")

print("\n--- Test 5: Next clear frames (must be silent) ---")
s, a, r = manager.evaluate([], 3.0, False)
print(f"Subsequent clear frame: speak={s} (Expected: False)")
