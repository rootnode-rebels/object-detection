"""
Generate High-Resolution Professional Wiring Schematic Diagram PNG
Raspberry Pi 5 (2GB) Smart Vision Assistant with Bi-Directional Logic Level Converter
"""

import os
import sys
from PIL import Image, ImageDraw, ImageFont

def create_schematic(output_path):
    W, H = 2600, 1750
    # Clean modern light palette
    BG_COLOR = (248, 250, 252)       # Slate 50
    PANEL_BG = (255, 255, 255)       # White
    PANEL_BORDER = (203, 213, 225)   # Slate 300
    HEADER_BG = (15, 23, 42)         # Slate 900
    TEXT_DARK = (15, 23, 42)         # Slate 900
    TEXT_MUTED = (71, 85, 105)       # Slate 600
    ACCENT_BLUE = (30, 64, 175)      # Blue 800
    
    # Wire colors
    WIRE_5V = (220, 38, 38)          # Red
    WIRE_3V3 = (234, 88, 12)         # Orange / Amber
    WIRE_GND = (30, 41, 59)          # Dark Slate / Black
    WIRE_TRIG = (202, 138, 4)        # Golden Yellow
    WIRE_ECHO_5V = (147, 51, 234)    # Purple (5V Echo)
    WIRE_ECHO_3V3 = (2, 132, 199)    # Sky Blue (3.3V Echo)
    WIRE_BTN = (13, 148, 136)        # Teal (Button)
    
    img = Image.new("RGBA", (W, H), BG_COLOR)
    draw = ImageDraw.Draw(img)

    # Fonts
    try:
        font_title = ImageFont.truetype("arialbd.ttf", 46)
        font_subtitle = ImageFont.truetype("arial.ttf", 24)
        font_section = ImageFont.truetype("arialbd.ttf", 26)
        font_label_lg = ImageFont.truetype("arialbd.ttf", 20)
        font_label = ImageFont.truetype("arialbd.ttf", 16)
        font_mono = ImageFont.truetype("consola.ttf", 15)
        font_mono_bold = ImageFont.truetype("consolab.ttf", 16)
        font_small = ImageFont.truetype("arial.ttf", 14)
        font_badge = ImageFont.truetype("arialbd.ttf", 13)
    except Exception:
        font_title = ImageFont.load_default()
        font_subtitle = font_section = font_label_lg = font_label = font_mono = font_mono_bold = font_small = font_badge = font_title

    # =========================================================================
    # 1. HEADER BANNER
    # =========================================================================
    draw.rectangle([(0, 0), (W, 110)], fill=HEADER_BG)
    draw.text((50, 22), "RASPBERRY PI 5 - SMART VISION ASSISTANT", fill=(255, 255, 255), font=font_title)
    draw.text((50, 74), "Master Hardware Wiring Blueprint with Active Bi-Directional Logic Level Converter (LLC)", fill=(147, 197, 253), font=font_subtitle)
    
    # Metadata badge top right
    draw.rectangle([(W - 480, 20), (W - 50, 90)], fill=(30, 41, 59), outline=(71, 85, 105), width=1)
    draw.text((W - 460, 30), "Target: Raspberry Pi 5 (2 GB RAM)", fill=(255, 255, 255), font=font_label)
    draw.text((W - 460, 56), "Standard: 40-Pin GPIO Header & 5V/3.3V LLC", fill=(148, 163, 184), font=font_small)

    # =========================================================================
    # 2. HELPER DRAWING FUNCTIONS
    # =========================================================================
    def draw_rounded_card(x1, y1, x2, y2, title="", header_color=ACCENT_BLUE, radius=12):
        draw.rounded_rectangle([(x1, y1), (x2, y2)], radius=radius, fill=PANEL_BG, outline=PANEL_BORDER, width=2)
        if title:
            draw.rounded_rectangle([(x1, y1), (x2, y1 + 44)], radius=radius, fill=header_color)
            draw.rectangle([(x1, y1 + 25), (x2, y1 + 44)], fill=header_color)
            draw.text((x1 + 18, y1 + 10), title, fill=(255, 255, 255), font=font_section)

    def draw_wire(points, color, width=4, label=None, label_pos=None):
        for i in range(len(points) - 1):
            draw.line([points[i], points[i+1]], fill=color, width=width)
        r = width + 2
        draw.ellipse([(points[0][0]-r, points[0][1]-r), (points[0][0]+r, points[0][1]+r)], fill=color)
        draw.ellipse([(points[-1][0]-r, points[-1][1]-r), (points[-1][0]+r, points[-1][1]+r)], fill=color)
        if label and label_pos:
            lx, ly = label_pos
            bbox = font_badge.getbbox(label)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            draw.rounded_rectangle([(lx - 6, ly - 4), (lx + tw + 6, ly + th + 4)], radius=4, fill=(255, 255, 255), outline=color, width=1)
            draw.text((lx, ly - 1), label, fill=color, font=font_badge)

    # =========================================================================
    # 3. COMPONENT CARDS LAYOUT
    # =========================================================================

    # --- CARD 1: Raspberry Pi 5 40-Pin GPIO Header (Left) ---
    RPI_X1, RPI_Y1, RPI_X2, RPI_Y2 = 60, 140, 780, 1280
    draw_rounded_card(RPI_X1, RPI_Y1, RPI_X2, RPI_Y2, "Raspberry Pi 5 - 40-Pin GPIO Header", header_color=(15, 23, 42))

    draw.text((RPI_X1 + 20, RPI_Y1 + 55), "Physical Header Layout (J8) | BCM GPIO Mapping", fill=TEXT_MUTED, font=font_small)

    col1_x = RPI_X1 + 210  # Odd pins
    col2_x = RPI_X1 + 510  # Even pins
    start_y = RPI_Y1 + 95
    row_h = 28

    pin_coords = {}

    gpio_info = [
        (1, "3.3V Power", 2, "5.0V Power"),
        (3, "GPIO 2 (SDA)", 4, "5.0V Power"),
        (5, "GPIO 3 (SCL)", 6, "GND (Ground)"),
        (7, "GPIO 4", 8, "GPIO 14 (TXD)"),
        (9, "GND (Ground)", 10, "GPIO 15 (RXD)"),
        (11, "GPIO 17 [BTN]", 12, "GPIO 18 (PCM)"),
        (13, "GPIO 27", 14, "GND (Ground)"),
        (15, "GPIO 22", 16, "GPIO 23 [TRIG]"),
        (17, "3.3V Power", 18, "GPIO 24 [ECHO]"),
        (19, "GPIO 10 (MOSI)", 20, "GND (Ground)"),
        (21, "GPIO 9 (MISO)", 22, "GPIO 25"),
        (23, "GPIO 11 (SCLK)", 24, "GPIO 8 (CE0)"),
        (25, "GND", 26, "GPIO 7 (CE1)"),
        (27, "GPIO 0 (ID_SD)", 28, "GPIO 1 (ID_SC)"),
        (29, "GPIO 5", 30, "GND"),
        (31, "GPIO 6", 32, "GPIO 12"),
        (33, "GPIO 13", 34, "GND"),
        (35, "GPIO 19", 36, "GPIO 16"),
        (37, "GPIO 26", 38, "GPIO 20"),
        (39, "GND", 40, "GPIO 21"),
    ]

    key_pins = {
        1: ("3.3V REF", WIRE_3V3),
        2: ("5V VCC", WIRE_5V),
        4: ("5V (ALT)", WIRE_5V),
        6: ("GND", WIRE_GND),
        9: ("BTN GND", WIRE_GND),
        11: ("GPIO 17", WIRE_BTN),
        14: ("GND", WIRE_GND),
        16: ("GPIO 23", WIRE_TRIG),
        18: ("GPIO 24", WIRE_ECHO_3V3)
    }

    draw.rounded_rectangle([(col1_x - 45, start_y - 10), (col2_x + 45, start_y + 20 * row_h + 5)], radius=8, fill=(30, 41, 59))

    for idx, (p_odd, name_odd, p_even, name_even) in enumerate(gpio_info):
        py = start_y + idx * row_h
        pin_coords[p_odd] = (col1_x, py)
        pin_coords[p_even] = (col2_x, py)

        is_odd_key = p_odd in key_pins
        odd_color = key_pins[p_odd][1] if is_odd_key else (148, 163, 184)
        draw.ellipse([(col1_x - 10, py - 10), (col1_x + 10, py + 10)], fill=odd_color, outline=(255, 255, 255) if is_odd_key else (51, 65, 85), width=2 if is_odd_key else 1)
        
        is_even_key = p_even in key_pins
        even_color = key_pins[p_even][1] if is_even_key else (148, 163, 184)
        draw.ellipse([(col2_x - 10, py - 10), (col2_x + 10, py + 10)], fill=even_color, outline=(255, 255, 255) if is_even_key else (51, 65, 85), width=2 if is_even_key else 1)

        draw.text((col1_x + 18, py - 7), f"{p_odd:2d}", fill=(255, 255, 255) if is_odd_key else (203, 213, 225), font=font_mono_bold if is_odd_key else font_mono)
        draw.text((col2_x - 36, py - 7), f"{p_even:2d}", fill=(255, 255, 255) if is_even_key else (203, 213, 225), font=font_mono_bold if is_even_key else font_mono)

        draw.text((col1_x - 195, py - 7), f"{name_odd:>16}", fill=odd_color if is_odd_key else (100, 116, 139), font=font_mono_bold if is_odd_key else font_mono)
        draw.text((col2_x + 55, py - 7), f"{name_even:<16}", fill=even_color if is_even_key else (100, 116, 139), font=font_mono_bold if is_even_key else font_mono)


    # --- CARD 2: Logic Level Converter Module (Center) ---
    LLC_X1, LLC_Y1, LLC_X2, LLC_Y2 = 980, 260, 1620, 940
    draw_rounded_card(LLC_X1, LLC_Y1, LLC_X2, LLC_Y2, "4-Channel Bi-Directional Logic Level Converter", header_color=(30, 64, 175))

    pcb_x1, pcb_y1, pcb_x2, pcb_y2 = LLC_X1 + 50, LLC_Y1 + 80, LLC_X2 - 50, LLC_Y2 - 40
    draw.rounded_rectangle([(pcb_x1, pcb_y1), (pcb_x2, pcb_y2)], radius=10, fill=(15, 23, 42), outline=(59, 130, 246), width=3)
    
    draw.text((pcb_x1 + 40, pcb_y1 + 18), "LOW VOLTAGE (3.3V)", fill=(147, 197, 253), font=font_label_lg)
    draw.text((pcb_x2 - 250, pcb_y1 + 18), "HIGH VOLTAGE (5.0V)", fill=(252, 165, 165), font=font_label_lg)
    draw.text((pcb_x1 + 180, pcb_y1 + 48), "BSS138 N-Channel MOSFET Array", fill=(148, 163, 184), font=font_small)

    llc_pins_lv = [
        ("LV", "3.3V Ref Power In", WIRE_3V3),
        ("GND", "Common Ground", WIRE_GND),
        ("LV1", "Echo Out (3.3V Safe)", WIRE_ECHO_3V3),
        ("LV2", "Trig In (3.3V Pulse)", WIRE_TRIG),
        ("LV3", "Spare Channel 3", (100, 116, 139)),
        ("LV4", "Spare Channel 4", (100, 116, 139)),
    ]

    llc_pins_hv = [
        ("HV", "5.0V Power In", WIRE_5V),
        ("GND", "Common Ground", WIRE_GND),
        ("HV1", "Echo In (5.0V Raw)", WIRE_ECHO_5V),
        ("HV2", "Trig Out (5.0V Boost)", WIRE_TRIG),
        ("HV3", "Spare Channel 3", (100, 116, 139)),
        ("HV4", "Spare Channel 4", (100, 116, 139)),
    ]

    llc_pin_coords = {}
    llc_start_y = pcb_y1 + 100
    llc_row_h = 70

    for i in range(6):
        py = llc_start_y + i * llc_row_h
        
        # LV Pin
        pin_lv_name, pin_lv_desc, col_lv = llc_pins_lv[i]
        pt_lv = (pcb_x1 + 25, py)
        llc_pin_coords[f"LV_{pin_lv_name}"] = pt_lv
        draw.ellipse([(pt_lv[0]-14, pt_lv[1]-14), (pt_lv[0]+14, pt_lv[1]+14)], fill=(30, 41, 59), outline=col_lv, width=3)
        draw.ellipse([(pt_lv[0]-6, pt_lv[1]-6), (pt_lv[0]+6, pt_lv[1]+6)], fill=col_lv)
        draw.text((pt_lv[0] + 28, py - 18), pin_lv_name, fill=(255, 255, 255), font=font_mono_bold)
        draw.text((pt_lv[0] + 28, py + 2), pin_lv_desc, fill=(148, 163, 184), font=font_badge)

        # HV Pin
        pin_hv_name, pin_hv_desc, col_hv = llc_pins_hv[i]
        pt_hv = (pcb_x2 - 25, py)
        llc_pin_coords[f"HV_{pin_hv_name}"] = pt_hv
        draw.ellipse([(pt_hv[0]-14, pt_hv[1]-14), (pt_hv[0]+14, pt_hv[1]+14)], fill=(30, 41, 59), outline=col_hv, width=3)
        draw.ellipse([(pt_hv[0]-6, pt_hv[1]-6), (pt_hv[0]+6, pt_hv[1]+6)], fill=col_hv)
        draw.text((pt_hv[0] - 80, py - 18), pin_hv_name, fill=(255, 255, 255), font=font_mono_bold)
        draw.text((pt_hv[0] - 180, py + 2), pin_hv_desc, fill=(148, 163, 184), font=font_badge)

        if i >= 2 and i <= 3:
            draw.line([(pcb_x1 + 220, py), (pcb_x2 - 220, py)], fill=(51, 65, 85), width=2)
            draw.polygon([(pcb_x1 + 245, py - 5), (pcb_x1 + 235, py), (pcb_x1 + 245, py + 5)], fill=(148, 163, 184))
            draw.polygon([(pcb_x2 - 245, py - 5), (pcb_x2 - 235, py), (pcb_x2 - 245, py + 5)], fill=(148, 163, 184))


    # --- CARD 3: HC-SR04 Ultrasonic Distance Sensor (Right) ---
    SONAR_X1, SONAR_Y1, SONAR_X2, SONAR_Y2 = 1820, 260, 2540, 940
    draw_rounded_card(SONAR_X1, SONAR_Y1, SONAR_X2, SONAR_Y2, "HC-SR04 Ultrasonic Sensor Module", header_color=(5, 150, 105))

    cyl_y = SONAR_Y1 + 130
    draw.ellipse([(SONAR_X1 + 60, cyl_y - 55), (SONAR_X1 + 170, cyl_y + 55)], fill=(226, 232, 240), outline=(100, 116, 139), width=3)
    draw.ellipse([(SONAR_X1 + 80, cyl_y - 35), (SONAR_X1 + 150, cyl_y + 35)], fill=(51, 65, 85))
    draw.text((SONAR_X1 + 95, cyl_y - 12), "T", fill=(255, 255, 255), font=font_section)
    draw.text((SONAR_X1 + 60, cyl_y + 65), "Transmitter", fill=TEXT_MUTED, font=font_small)

    draw.ellipse([(SONAR_X2 - 170, cyl_y - 55), (SONAR_X2 - 60, cyl_y + 55)], fill=(226, 232, 240), outline=(100, 116, 139), width=3)
    draw.ellipse([(SONAR_X2 - 150, cyl_y - 35), (SONAR_X2 - 80, cyl_y + 35)], fill=(51, 65, 85))
    draw.text((SONAR_X2 - 135, cyl_y - 12), "R", fill=(255, 255, 255), font=font_section)
    draw.text((SONAR_X2 - 165, cyl_y + 65), "Receiver", fill=TEXT_MUTED, font=font_small)

    sonar_pins = [
        ("VCC", "5V DC Power Input", WIRE_5V),
        ("TRIG", "Trigger Pulse (5V)", WIRE_TRIG),
        ("ECHO", "Echo Return (5V Output)", WIRE_ECHO_5V),
        ("GND", "Ground (0V)", WIRE_GND)
    ]
    sonar_coords = {}
    sonar_start_y = SONAR_Y1 + 280
    sonar_row_h = 75

    for i, (pname, pdesc, pcol) in enumerate(sonar_pins):
        py = sonar_start_y + i * sonar_row_h
        pt = (SONAR_X1 + 35, py)
        sonar_coords[pname] = pt
        draw.ellipse([(pt[0]-14, pt[1]-14), (pt[0]+14, pt[1]+14)], fill=(30, 41, 59), outline=pcol, width=3)
        draw.ellipse([(pt[0]-6, pt[1]-6), (pt[0]+6, pt[1]+6)], fill=pcol)
        draw.text((pt[0] + 28, py - 18), pname, fill=TEXT_DARK, font=font_section)
        draw.text((pt[0] + 28, py + 8), pdesc, fill=TEXT_MUTED, font=font_badge)


    # --- CARD 4: Tactile Push Button (Bottom Center) ---
    BTN_X1, BTN_Y1, BTN_X2, BTN_Y2 = 980, 1000, 1620, 1280
    draw_rounded_card(BTN_X1, BTN_Y1, BTN_X2, BTN_Y2, "Tactile Push Button (Surroundings Scan)", header_color=(13, 148, 136))

    btn_cx, btn_cy = (BTN_X1 + BTN_X2) // 2, BTN_Y1 + 105
    draw.rounded_rectangle([(btn_cx - 60, btn_cy - 45), (btn_cx + 60, btn_cy + 45)], radius=8, fill=(30, 41, 59), outline=(15, 23, 42), width=2)
    draw.ellipse([(btn_cx - 30, btn_cy - 30), (btn_cx + 30, btn_cy + 30)], fill=(220, 38, 38))
    draw.text((btn_cx - 24, btn_cy - 9), "PRESS", fill=(255, 255, 255), font=font_badge)

    btn_t1 = (btn_cx - 60, btn_cy)
    btn_t2 = (btn_cx + 60, btn_cy)
    draw.ellipse([(btn_t1[0]-8, btn_t1[1]-8), (btn_t1[0]+8, btn_t1[1]+8)], fill=WIRE_BTN)
    draw.ellipse([(btn_t2[0]-8, btn_t2[1]-8), (btn_t2[0]+8, btn_t2[1]+8)], fill=WIRE_GND)

    draw.text((BTN_X1 + 40, BTN_Y1 + 175), "Terminal 1 -> Pi Pin 11 (GPIO 17)", fill=WIRE_BTN, font=font_label)
    draw.text((BTN_X1 + 40, BTN_Y1 + 205), "Terminal 2 -> Pi Pin 9 / Pin 14 (GND)", fill=TEXT_DARK, font=font_label)
    draw.text((BTN_X1 + 40, BTN_Y1 + 235), "[pull_up=True active in Python - Zero external resistors needed!]", fill=(5, 150, 105), font=font_small)


    # --- CARD 5: Peripherals (USB Camera & Bluetooth Audio) (Bottom Right) ---
    PER_X1, PER_Y1, PER_X2, PER_Y2 = 1820, 1000, 2540, 1280
    draw_rounded_card(PER_X1, PER_Y1, PER_X2, PER_Y2, "Camera & Audio Subsystems", header_color=(2, 132, 199))

    draw.rounded_rectangle([(PER_X1 + 30, PER_Y1 + 65), (PER_X2 - 30, PER_Y1 + 145)], radius=8, fill=(241, 245, 249), outline=PANEL_BORDER, width=1)
    draw.text((PER_X1 + 48, PER_Y1 + 75), "USB Webcam (/dev/video0)", fill=TEXT_DARK, font=font_label_lg)
    draw.text((PER_X1 + 48, PER_Y1 + 102), "Port: BLACK USB 2.0 Port on Pi 5 (Avoids xHCI timing jitter)", fill=(220, 38, 38), font=font_small)
    draw.text((PER_X1 + 48, PER_Y1 + 122), "Encoding: Hardware MJPEG (cv2.CAP_PROP_FOURCC = 'MJPG')", fill=TEXT_MUTED, font=font_small)

    draw.rounded_rectangle([(PER_X1 + 30, PER_Y1 + 160), (PER_X2 - 30, PER_Y1 + 245)], radius=8, fill=(241, 245, 249), outline=PANEL_BORDER, width=1)
    draw.text((PER_X1 + 48, PER_Y1 + 172), "boAt Rockerz 425 Bluetooth Headset", fill=TEXT_DARK, font=font_label_lg)
    draw.text((PER_X1 + 48, PER_Y1 + 199), "Sink: PipeWire / ALSA A2DP (MAC: 41:42:DA:D8:8C:5D)", fill=ACCENT_BLUE, font=font_small)
    draw.text((PER_X1 + 48, PER_Y1 + 220), "Speech: Non-blocking espeak-ng / AssistiveAlertManager", fill=TEXT_MUTED, font=font_small)


    # =========================================================================
    # 4. WIRING TRACES
    # =========================================================================

    # Wire 1: 3.3V Power (Pi Pin 1 -> LLC LV)
    p_pin1 = pin_coords[1]
    p_llc_lv = llc_pin_coords["LV_LV"]
    draw_wire([
        (p_pin1[0] - 12, p_pin1[1]),
        (RPI_X1 - 25, p_pin1[1]),
        (RPI_X1 - 25, 200),
        (LLC_X1 - 30, 200),
        (LLC_X1 - 30, p_llc_lv[1]),
        (p_llc_lv[0], p_llc_lv[1])
    ], color=WIRE_3V3, width=4, label="3.3V REF", label_pos=(RPI_X1 + 10, 185))

    # Wire 2: 5.0V Power (Pi Pin 2 -> LLC HV & HC-SR04 VCC)
    p_pin2 = pin_coords[2]
    p_llc_hv = llc_pin_coords["HV_HV"]
    p_sonar_vcc = sonar_coords["VCC"]
    draw_wire([
        (p_pin2[0] + 12, p_pin2[1]),
        (RPI_X2 + 40, p_pin2[1]),
        (RPI_X2 + 40, 220),
        (1740, 220),
        (1740, p_llc_hv[1]),
        (p_llc_hv[0], p_llc_hv[1])
    ], color=WIRE_5V, width=4, label="5.0V VCC", label_pos=(RPI_X2 + 55, 205))

    draw_wire([
        (1740, 220),
        (SONAR_X1 - 30, 220),
        (SONAR_X1 - 30, p_sonar_vcc[1]),
        (p_sonar_vcc[0], p_sonar_vcc[1])
    ], color=WIRE_5V, width=4)

    # Wire 3: Common Ground (Pi Pin 6 -> LLC GND & HC-SR04 GND)
    p_pin6 = pin_coords[6]
    p_llc_gnd_lv = llc_pin_coords["LV_GND"]
    p_llc_gnd_hv = llc_pin_coords["HV_GND"]
    p_sonar_gnd = sonar_coords["GND"]
    draw_wire([
        (p_pin6[0] + 12, p_pin6[1]),
        (RPI_X2 + 65, p_pin6[1]),
        (RPI_X2 + 65, 240),
        (920, 240),
        (920, p_llc_gnd_lv[1]),
        (p_llc_gnd_lv[0], p_llc_gnd_lv[1])
    ], color=WIRE_GND, width=4, label="COMMON GND", label_pos=(RPI_X2 + 80, 225))

    draw_wire([
        (p_llc_gnd_hv[0], p_llc_gnd_hv[1]),
        (1760, p_llc_gnd_hv[1]),
        (1760, p_sonar_gnd[1]),
        (p_sonar_gnd[0], p_sonar_gnd[1])
    ], color=WIRE_GND, width=4)

    # Wire 4: Trigger Signal (Pi Pin 16 [GPIO 23] -> LLC LV2 -> LLC HV2 -> Sonar TRIG)
    p_pin16 = pin_coords[16]
    p_llc_lv2 = llc_pin_coords["LV_LV2"]
    p_llc_hv2 = llc_pin_coords["HV_HV2"]
    p_sonar_trig = sonar_coords["TRIG"]
    draw_wire([
        (p_pin16[0] + 12, p_pin16[1]),
        (RPI_X2 + 90, p_pin16[1]),
        (RPI_X2 + 90, p_llc_lv2[1]),
        (p_llc_lv2[0], p_llc_lv2[1])
    ], color=WIRE_TRIG, width=5, label="TRIG 3.3V (GPIO 23)", label_pos=(RPI_X2 + 105, p_pin16[1] - 12))

    draw_wire([
        (p_llc_hv2[0], p_llc_hv2[1]),
        (1780, p_llc_hv2[1]),
        (1780, p_sonar_trig[1]),
        (p_sonar_trig[0], p_sonar_trig[1])
    ], color=WIRE_TRIG, width=5, label="TRIG 5.0V (Boosted)", label_pos=(1640, p_llc_hv2[1] - 12))

    # Wire 5: Echo Signal (Sonar ECHO -> LLC HV1 -> LLC LV1 -> Pi Pin 18 [GPIO 24])
    p_pin18 = pin_coords[18]
    p_llc_lv1 = llc_pin_coords["LV_LV1"]
    p_llc_hv1 = llc_pin_coords["HV_HV1"]
    p_sonar_echo = sonar_coords["ECHO"]
    draw_wire([
        (p_sonar_echo[0], p_sonar_echo[1]),
        (1720, p_sonar_echo[1]),
        (1720, p_llc_hv1[1]),
        (p_llc_hv1[0], p_llc_hv1[1])
    ], color=WIRE_ECHO_5V, width=5, label="ECHO 5.0V (Raw)", label_pos=(1640, p_llc_hv1[1] - 12))

    draw_wire([
        (p_llc_lv1[0], p_llc_lv1[1]),
        (RPI_X2 + 115, p_llc_lv1[1]),
        (RPI_X2 + 115, p_pin18[1]),
        (p_pin18[0] + 12, p_pin18[1])
    ], color=WIRE_ECHO_3V3, width=5, label="ECHO 3.3V Safe (GPIO 24)", label_pos=(RPI_X2 + 105, p_pin18[1] + 8))

    # Wire 6: Tactile Button
    p_pin11 = pin_coords[11]
    p_pin9 = pin_coords[9]
    draw_wire([
        (p_pin11[0] - 12, p_pin11[1]),
        (RPI_X1 - 45, p_pin11[1]),
        (RPI_X1 - 45, 1105),
        (btn_t1[0], 1105)
    ], color=WIRE_BTN, width=4, label="BTN SIGNAL (GPIO 17)", label_pos=(RPI_X1 - 35, 1070))

    draw_wire([
        (p_pin9[0] - 12, p_pin9[1]),
        (RPI_X1 - 65, p_pin9[1]),
        (RPI_X1 - 65, 1125),
        (btn_t2[0], 1125)
    ], color=WIRE_GND, width=4, label="BTN GND", label_pos=(RPI_X1 - 55, 1140))


    # =========================================================================
    # 5. BOTTOM SECTION: QUICK PIN TABLE & VERIFICATION CHECKLIST
    # =========================================================================
    TAB_X1, TAB_Y1, TAB_X2, TAB_Y2 = 60, 1320, W - 60, H - 40
    draw_rounded_card(TAB_X1, TAB_Y1, TAB_X2, TAB_Y2, "Quick Pin Reference & Hardware Verification Guide", header_color=(15, 23, 42))

    c1_x = TAB_X1 + 30
    c2_x = TAB_X1 + 650
    c3_x = TAB_X1 + 1270
    c4_x = TAB_X1 + 1890

    # Col 1: Pi 5 Pinout Table
    draw.text((c1_x, TAB_Y1 + 60), "1. Raspberry Pi 5 Header", fill=ACCENT_BLUE, font=font_section)
    lines_c1 = [
        ("Pin 1 (3.3V)", "-> LLC 'LV' Reference Input"),
        ("Pin 2 (5.0V)", "-> LLC 'HV' & HC-SR04 VCC"),
        ("Pin 6 (GND)", "-> Common Ground Rail"),
        ("Pin 11 (GPIO 17)", "-> Push Button Terminal 1"),
        ("Pin 16 (GPIO 23)", "-> LLC 'LV2' (TRIG Output)"),
        ("Pin 18 (GPIO 24)", "-> LLC 'LV1' (ECHO Input - 3.3V Safe)"),
    ]
    for idx, (l1, l2) in enumerate(lines_c1):
        yy = TAB_Y1 + 100 + idx * 32
        draw.text((c1_x, yy), l1, fill=TEXT_DARK, font=font_label)
        draw.text((c1_x + 190, yy), l2, fill=TEXT_MUTED, font=font_small)

    # Col 2: Level Converter Mapping
    draw.text((c2_x, TAB_Y1 + 60), "2. Level Converter Pinout", fill=ACCENT_BLUE, font=font_section)
    lines_c2 = [
        ("LV Side:", "Pin 1 (3.3V) & Pin 6 (GND)"),
        ("HV Side:", "Pin 2 (5.0V) & Pin 6/14 (GND)"),
        ("LV1 <-> HV1:", "ECHO Channel (5V in -> 3.3V out)"),
        ("LV2 <-> HV2:", "TRIG Channel (3.3V in -> 5V out)"),
        ("Protection:", "Active MOSFET prevents >3.3V to Pi"),
        ("Channels:", "Bi-directional high-speed N-Channel"),
    ]
    for idx, (l1, l2) in enumerate(lines_c2):
        yy = TAB_Y1 + 100 + idx * 32
        draw.text((c2_x, yy), l1, fill=TEXT_DARK, font=font_label)
        draw.text((c2_x + 150, yy), l2, fill=TEXT_MUTED, font=font_small)

    # Col 3: HC-SR04 & Button Mapping
    draw.text((c3_x, TAB_Y1 + 60), "3. Sensors & Peripherals", fill=ACCENT_BLUE, font=font_section)
    lines_c3 = [
        ("HC-SR04 VCC:", "5.0V from Pi Pin 2 / Pin 4"),
        ("HC-SR04 GND:", "Common Ground from Pi Pin 6/14"),
        ("HC-SR04 TRIG:", "LLC 'HV2' (Clean 5.0V pulse)"),
        ("HC-SR04 ECHO:", "LLC 'HV1' (5.0V raw pulse)"),
        ("Push Button:", "Pin 11 (GPIO 17) & Pin 14 (GND)"),
        ("USB Webcam:", "Plugged into BLACK USB 2.0 Port"),
    ]
    for idx, (l1, l2) in enumerate(lines_c3):
        yy = TAB_Y1 + 100 + idx * 32
        draw.text((c3_x, yy), l1, fill=TEXT_DARK, font=font_label)
        draw.text((c3_x + 160, yy), l2, fill=TEXT_MUTED, font=font_small)

    # Col 4: Pre-Flight Check & Commands
    draw.text((c4_x, TAB_Y1 + 60), "4. Hardware Diagnostic Test", fill=ACCENT_BLUE, font=font_section)
    lines_c4 = [
        "1. Check Common GND is connected.",
        "2. Check LV=3.3V and HV=5.0V.",
        "3. Run automated verification on Pi:",
        "   $ cd ~/pi5_2gb_assistant",
        "   $ python3 test_rpi_hardware.py",
        "4. Launch AI Assistant:",
        "   $ python3 smart_assistant.py --headless",
    ]
    for idx, line in enumerate(lines_c4):
        yy = TAB_Y1 + 100 + idx * 28
        col = (5, 150, 105) if "$" in line else TEXT_DARK
        draw.text((c4_x, yy), line, fill=col, font=font_mono_bold if "$" in line else font_small)

    img.save(output_path, "PNG", quality=95)
    print(f"[SUCCESS] High-resolution schematic diagram created: {output_path}")

    jpg_path = os.path.splitext(output_path)[0] + ".jpg"
    img.convert("RGB").save(jpg_path, "JPEG", quality=92)
    print(f"[SUCCESS] High-resolution JPG copy created: {jpg_path}")
    return output_path, jpg_path

if __name__ == "__main__":
    out_dir = r"D:\Projects\SSIT\pi5_2gb_assistant"
    png_file = os.path.join(out_dir, "Raspberry_Pi_5_Wiring_Schematic_LLC.png")
    create_schematic(png_file)
