"""Crop and annotate robot mechanism photos for the FTC portfolio."""

from PIL import Image, ImageDraw, ImageFont, ImageOps
import os

ROBOT_DIR = os.path.join("images", "robot")
OUTPUT_DIR = "images"


def get_font(size):
    for path in [r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\arial.ttf",
                 r"C:\Windows\Fonts\calibrib.ttf"]:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()


FONT = get_font(20)
ACCENT = (255, 215, 0)  # Gold


def draw_label(draw, text, label_pos, target_pos, accent=ACCENT):
    """Draw a label box with line(s) pointing to target(s)."""
    lx, ly = label_pos
    bbox = draw.textbbox((lx, ly), text, font=FONT)
    pad = 6

    # Background box aligned to actual text bounds for consistent margins
    draw.rectangle([bbox[0] - pad, bbox[1] - pad, bbox[2] + pad, bbox[3] + pad],
                   fill=(0, 0, 0, 180), outline=accent, width=2)
    draw.text((lx, ly), text, fill="white", font=FONT)

    if target_pos:
        targets = target_pos if isinstance(target_pos, list) else [target_pos]
        cx = (bbox[0] + bbox[2]) / 2
        cy = (bbox[1] + bbox[3]) / 2
        # For multiple targets, compute one shared start point from the average
        avg_tx = sum(t[0] for t in targets) / len(targets)
        avg_ty = sum(t[1] for t in targets) / len(targets)
        if abs(avg_tx - cx) > abs(avg_ty - cy):
            start = (bbox[2] + pad if avg_tx > cx else bbox[0] - pad, cy)
        else:
            start = (cx, bbox[3] + pad if avg_ty > cy else bbox[1] - pad)
        for tx, ty in targets:
            draw.line([start, (tx, ty)], fill=accent, width=3)
            r = 7
            draw.ellipse([tx - r, ty - r, tx + r, ty + r], outline=accent, width=3)


def sc(x, y, crop):
    """Scale coordinates from original 1200x900 space to cropped+resized space."""
    cx, cy, cx2, cy2 = crop
    scale = 900 / (cx2 - cx)
    return (int((x - cx) * scale), int((y - cy) * scale))


def annotate(source, output, crop, annotations):
    """Load, crop, resize, and annotate a photo."""
    img = Image.open(os.path.join(ROBOT_DIR, source))
    img = ImageOps.exif_transpose(img)
    if crop:
        img = img.crop(crop)
    w, h = img.size
    new_w = 900
    new_h = int(h * new_w / w)
    img = img.resize((new_w, new_h), Image.LANCZOS)

    img = img.convert("RGBA")
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for ann in annotations:
        draw_label(draw, ann["text"], ann["pos"], ann.get("target"))
    img = Image.alpha_composite(img, overlay).convert("RGB")

    out = os.path.join(OUTPUT_DIR, output)
    img.save(out, "JPEG", quality=90)
    print(f"  {output} ({img.size[0]}x{img.size[1]})")


# ── Image definitions ─────────────────────────────────────────────────────────
# All pos/target coordinates are in original 1200x900 space, converted via sc()

# 1. Robot front view → Think Award overview
C1 = (20, 0, 1180, 860)
IMG1 = {
    "source": "20260409_124043307_iOS.jpg",
    "output": "robot-front-annotated.jpg",
    "crop": C1,
    "annotations": [
        {"text": "Limelight 3A",   "pos": sc(450, 10, C1),  "target": sc(610, 68, C1)},
        {"text": "Launch Ramps",   "pos": sc(790, 10, C1),   "target": [sc(494, 180, C1), sc(673, 180, C1)]},
        {"text": "Flywheels",      "pos": sc(40, 170, C1),   "target": [sc(477, 286, C1), sc(678, 291, C1)]},
        {"text": "Googly Eyes",    "pos": sc(750, 380, C1),  "target": [sc(413, 480, C1), sc(746, 487, C1)]},
        {"text": "Intake Rollers",  "pos": sc(950, 530, C1),  "target": sc(638, 645, C1)},
        {"text": "Mecanum Wheels", "pos": sc(40, 600, C1),   "target": [sc(277, 680, C1), sc(870, 707, C1)]},
    ],
}

# 2. Dual flywheels → Control Award - Shooter
C2 = (30, 50, 1170, 830)
IMG2 = {
    "source": "20260409_125029030_iOS.jpg",
    "output": "dual-flywheels-annotated.jpg",
    "crop": C2,
    "annotations": [
        {"text": "Flywheel Motors",    "pos": sc(310, 60, C2),   "target": [sc(336, 264, C2), sc(763, 253, C2)]},
        {"text": "Intake Bootkickers", "pos": sc(870, 270, C2),  "target": sc(938, 380, C2)},
        {"text": "Flywheels",          "pos": sc(625, 470, C2),  "target": [sc(418, 583, C2), sc(754, 597, C2)]},
        {"text": "Feeder Bootkicker",  "pos": sc(870, 520, C2),  "target": sc(963, 604, C2)},
        {"text": "Diverter",           "pos": sc(615, 620, C2),  "target": sc(380, 740, C2)},
    ],
}

# 3. Intake with balls → Control Award - Intake
C3 = (30, 60, 1170, 820)
IMG3 = {
    "source": "20260409_124404075_iOS.jpg",
    "output": "intake-annotated.jpg",
    "crop": C3,
    "annotations": [
        {"text": "Intake Bootkicker", "pos": sc(320, 80, C3),  "target": sc(413, 222, C3)},
        {"text": "Intake Rollers",    "pos": sc(100, 760, C3),  "target": sc(522, 689, C3)},
        {"text": "Chain Drive",       "pos": sc(850, 250, C3),  "target": sc(758, 282, C3)},
    ],
}

# 4. Indicator lights + Pinpoint odometry → Control Award
C4 = (30, 20, 1170, 820)
IMG4 = {
    "source": "20260409_124322878_iOS.jpg",
    "output": "lights-odometry-annotated.jpg",
    "crop": C4,
    "annotations": [
        {"text": "Indicator Lights",  "pos": sc(380, 50, C4),  "target": [sc(413, 194, C4), sc(702, 202, C4), sc(575, 479, C4)]},
        {"text": "Power Switch",      "pos": sc(220, 680, C4), "target": sc(485, 645, C4)},
        {"text": "Battery",           "pos": sc(780, 660, C4), "target": sc(710, 640, C4)},
    ],
}

# 5. Launcher top-down → Control Award - Shooter
C5 = (30, 20, 1170, 830)
IMG5 = {
    "source": "20260409_124242445_iOS.jpg",
    "output": "launcher-topdown-annotated.jpg",
    "crop": C5,
    "annotations": [
        {"text": "Launch Ramps",    "pos": sc(730, 30, C5),   "target": [sc(879, 394, C5), sc(769, 263, C5)]},
        {"text": "Flywheels",       "pos": sc(347, 400, C5),  "target": [sc(538, 304, C5), sc(609, 470, C5)]},
        {"text": "Feeder Servos",   "pos": sc(40, 500, C5),   "target": [sc(445, 249, C5), sc(587, 562, C5)]},
    ],
}

# 6. Color sensor close-up → Control Award - Sensors
C6 = (50, 80, 1150, 780)
IMG6 = {
    "source": "20260409_124622704_iOS.jpg",
    "output": "color-sensor-annotated.jpg",
    "crop": C6,
    "annotations": [
        {"text": "Intake Motor",       "pos": sc(700, 100, C6),  "target": sc(411, 98, C6)},
        {"text": "Intake Wheels",      "pos": sc(900, 310, C6),  "target": sc(657, 223, C6)},
        {"text": "Front Color Sensor", "pos": sc(150, 530, C6),  "target": sc(339, 389, C6)},
        {"text": "Diverter",           "pos": sc(625, 522, C6),  "target": sc(890, 622, C6)},
    ],
}

# 7. Underside view → Control Award - Drivetrain/Odometry
C7 = (20, 30, 1180, 870)
IMG7 = {
    "source": "20260409_124542681_iOS.jpg",
    "output": "underside-annotated.jpg",
    "crop": C7,
    "annotations": [
        {"text": "Diverter",              "pos": sc(619, 270, C7),  "target": sc(481, 343, C7)},
        {"text": "Diverter Servo",        "pos": sc(690, 474, C7),  "target": sc(562, 491, C7)},
        {"text": "Drivetrain\nMotors",    "pos": sc(58, 539, C7),   "target": [sc(252, 456, C7), sc(311, 633, C7)]},
        {"text": "Odometry Pods",         "pos": sc(496, 648, C7),  "target": [sc(458, 764, C7), sc(597, 745, C7)]},
    ],
}

ALL_IMAGES = [IMG1, IMG2, IMG3, IMG4, IMG5, IMG6, IMG7]


# ── Diagrams ──────────────────────────────────────────────────────────────────

def generate_shootall_diagram():
    """Generate the ShootAll state machine flowchart with ball positions."""
    import math

    W, H = 900, 650
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)

    font_box = get_font(13)
    font_sm = get_font(12)
    font_title = get_font(18)
    font_heading = get_font(14)
    BLUE = (0, 82, 155)
    GREEN = (46, 139, 87)
    RED = (200, 50, 50)
    GRAY = (100, 100, 100)
    DARK = (40, 40, 40)
    ORANGE = (220, 140, 0)

    def draw_box(x, y, w, h, text, fill="white", outline=BLUE):
        draw.rounded_rectangle([x, y, x+w, y+h], radius=8, fill=fill, outline=outline, width=2)
        lines = text.split("\n")
        total_h = len(lines) * 16
        start_y = y + (h - total_h) // 2
        for i, line in enumerate(lines):
            bbox = draw.textbbox((0, 0), line, font=font_box)
            tw = bbox[2] - bbox[0]
            draw.text((x + (w - tw) // 2, start_y + i * 16), line, fill=DARK, font=font_box)

    def draw_diamond(cx, cy, w, h, text, outline=GREEN):
        pts = [(cx, cy-h//2), (cx+w//2, cy), (cx, cy+h//2), (cx-w//2, cy)]
        draw.polygon(pts, fill="white", outline=outline, width=2)
        lines = text.split("\n")
        total_h = len(lines) * 15
        start_y = cy - total_h // 2
        for i, line in enumerate(lines):
            bbox = draw.textbbox((0, 0), line, font=font_sm)
            tw = bbox[2] - bbox[0]
            draw.text((cx - tw//2, start_y + i*15), line, fill=DARK, font=font_sm)

    def arr(x1, y1, x2, y2, label="", color=GRAY):
        draw.line([(x1, y1), (x2, y2)], fill=color, width=2)
        angle = math.atan2(y2-y1, x2-x1)
        s = 8
        draw.polygon([(x2, y2),
            (x2-s*math.cos(angle-.4), y2-s*math.sin(angle-.4)),
            (x2-s*math.cos(angle+.4), y2-s*math.sin(angle+.4))], fill=color)
        if label:
            mx, my = (x1+x2)//2, (y1+y2)//2
            bbox = draw.textbbox((0, 0), label, font=font_sm)
            draw.text((mx - (bbox[2]-bbox[0])//2, my-12), label, fill=color, font=font_sm)

    # ── Ball position diagram (top-left) — paste from PowerPoint render ──
    ball_img_path = os.path.join(OUTPUT_DIR, "ball-positions.png")
    if os.path.exists(ball_img_path):
        ball_img = Image.open(ball_img_path)
        # Scale to fill the top-left area beside the flowchart
        bh = 310
        bw = int(ball_img.size[0] * bh / ball_img.size[1])
        ball_img = ball_img.resize((bw, bh), Image.LANCZOS)
        img.paste(ball_img, (10, 5))

    # ── Title ──
    draw.text((W//2-80, 10), "ShootAll State Machine", fill=BLUE, font=font_title)
    draw.text((W//2-60, 32), "(JeffScoring.updateAll)", fill=GRAY, font=font_sm)

    # Start
    draw_box(420, 55, 160, 32, "shootAll() called", fill=(230, 245, 255))
    arr(500, 87, 500, 112)

    # Decision nodes and action boxes
    decisions = [
        (145, "Front ball\ndetected?", "Shoot opposite side\nfrom diverter"),
        (230, "Both sides\nhave balls?", "Shoot based on\ndiverter position"),
        (315, "Right ball\ndetected?", "diverterRight()\nshootRight()"),
        (400, "Left ball\ndetected?", "diverterLeft()\nshootLeft()"),
    ]
    for cy, q, a in decisions:
        draw_diamond(500, cy, 220, 52, q)
        arr(500, cy+26, 500, cy+45)
        draw.text((505, cy+28), "No", fill=GRAY, font=font_sm)
        arr(610, cy, 700, cy, color=GREEN)
        draw.text((640, cy-16), "Yes", fill=GREEN, font=font_sm)
        draw_box(700, cy-18, 185, 36, a, fill=(230, 255, 230), outline=GREEN)

    # Done box
    draw_box(425, 465, 150, 32, "allShoot = false", fill=(255, 240, 230), outline=RED)

    # Loop arrows
    for cy, _, _ in decisions:
        arr(885, cy, 885, 98, color=(200, 200, 200))
    arr(885, 98, 580, 87, color=(200, 200, 200))

    # Info boxes at bottom
    draw_box(15, 510, 280, 80, "", fill=(245, 245, 255))
    draw.text((25, 514), "Sensors Used:", fill=BLUE, font=font_heading)
    for i, t in enumerate(["Rev Color Sensor V3 (\u00d74)",
                           "Distance threshold for ball detection",
                           "Diverter position (servo state)",
                           "Robot pose for flywheel speed"]):
        draw.text((25, 530 + i*14), "\u2022 " + t, fill=DARK, font=font_sm)

    draw_box(310, 510, 280, 80, "", fill=(245, 255, 245), outline=GREEN)
    draw.text((320, 514), "Concurrent Actions:", fill=GREEN, font=font_heading)
    for i, t in enumerate(["Intake runs while launching",
                           "Intake stops if 3 balls held",
                           "Flywheel speed auto-adjusts",
                           "  by distance to goal"]):
        draw.text((320, 530 + i*14), "\u2022 " + t if not t.startswith(" ") else t,
                  fill=DARK, font=font_sm)

    draw_box(605, 510, 280, 80, "", fill=(255, 250, 240), outline=ORANGE)
    draw.text((615, 514), "Color Sensors detect:", fill=ORANGE, font=font_heading)
    for i, t in enumerate(["Ball presence (distance < threshold)",
                           "Ball color (for indicator lights)",
                           "Front: which side diverter faces",
                           "Sides: left/right launcher loaded"]):
        draw.text((615, 530 + i*14), "\u2022 " + t, fill=DARK, font=font_sm)

    out = os.path.join(OUTPUT_DIR, "shootall-diagram.jpg")
    img.save(out, "JPEG", quality=95)
    print(f"  shootall-diagram.jpg ({W}x{H})")


def generate_launcher_diagram():
    """Generate the Launcher state machine diagram."""
    import math

    W, H = 900, 420
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)

    font_box = get_font(14)
    font_sm = get_font(12)
    font_xs = get_font(11)
    font_title = get_font(18)
    font_heading = get_font(14)
    BLUE = (0, 82, 155)
    GREEN = (46, 139, 87)
    RED = (200, 50, 50)
    GRAY = (100, 100, 100)
    DARK = (40, 40, 40)
    ORANGE = (220, 140, 0)
    PURPLE = (100, 60, 160)

    def arr(x1, y1, x2, y2, color=GRAY):
        draw.line([(x1, y1), (x2, y2)], fill=color, width=2)
        angle = math.atan2(y2-y1, x2-x1)
        s = 10
        draw.polygon([(x2, y2),
            (x2-s*math.cos(angle-.4), y2-s*math.sin(angle-.4)),
            (x2-s*math.cos(angle+.4), y2-s*math.sin(angle+.4))], fill=color)

    def state_box(cx, cy, w, h, name, desc, fill, outline):
        x, y = cx-w//2, cy-h//2
        draw.rounded_rectangle([x, y, x+w, y+h], radius=10, fill=fill, outline=outline, width=3)
        bbox = draw.textbbox((0, 0), name, font=font_box)
        tw = bbox[2] - bbox[0]
        draw.text((cx - tw//2, cy - 16), name, fill=DARK, font=font_box)
        bbox = draw.textbbox((0, 0), desc, font=font_xs)
        tw = bbox[2] - bbox[0]
        draw.text((cx - tw//2, cy + 4), desc, fill=GRAY, font=font_xs)

    # Title
    draw.text((W//2-150, 8), "Launcher State Machine", fill=BLUE, font=font_title)
    draw.text((W//2-50, 30), "(JeffLauncher)", fill=GRAY, font=font_sm)

    # States - horizontal layout with more gap for labels
    sy = 120
    states = [
        (90, sy, "IDLE", "Waiting", (235, 245, 255), BLUE),
        (310, sy, "SPIN_UP", "Flywheel starting", (255, 245, 220), ORANGE),
        (560, sy, "LAUNCH", "Start feeder", (230, 255, 230), GREEN),
        (790, sy, "LAUNCHING", "Feeding ball", (240, 225, 255), PURPLE),
    ]
    for cx, cy, name, desc, fill, outline in states:
        state_box(cx, cy, 150, 55, name, desc, fill, outline)

    # Arrows between states with labels centered above
    # IDLE -> SPIN_UP
    arr(165, sy, 235, sy, color=ORANGE)
    draw.text((175, sy-22), "shoot()", fill=ORANGE, font=font_sm)

    # SPIN_UP -> LAUNCH
    arr(385, sy, 485, sy, color=GREEN)
    draw.text((400, sy-28), "flywheel at", fill=GREEN, font=font_xs)
    draw.text((400, sy-14), "min speed", fill=GREEN, font=font_xs)

    # LAUNCH -> LAUNCHING
    arr(635, sy, 715, sy, color=PURPLE)
    draw.text((643, sy-28), "feeder on,", fill=PURPLE, font=font_xs)
    draw.text((643, sy-14), "immediate", fill=PURPLE, font=font_xs)

    # LAUNCHING -> IDLE (curved arrow back)
    py = sy + 55
    draw.line([(790, sy+28), (790, py)], fill=RED, width=2)
    draw.line([(790, py), (90, py)], fill=RED, width=2)
    arr(90, py, 90, sy+28, color=RED)
    draw.text((300, py+4), "ball gone (sensor) OR timeout (3s) \u2192 feeder off", fill=RED, font=font_sm)

    # Details boxes below
    by = 230

    # Flywheel box
    draw_x = 15
    draw.rounded_rectangle([draw_x, by, draw_x+270, by+170], radius=8,
                           fill=(255, 245, 220), outline=ORANGE, width=1)
    draw.text((draw_x+10, by+5), "Flywheel Control", fill=ORANGE, font=font_heading)
    details = [
        "Motor spins up on SPIN_UP",
        "Speed set by distance to goal:",
        "  \u2022 Close range: lower power",
        "  \u2022 Far range: higher power",
        "Checks hasReachedMinSpeed()",
        "  before allowing launch",
        "Stays spinning between shots",
    ]
    for i, t in enumerate(details):
        draw.text((draw_x+10, by+24 + i*18), t, fill=DARK, font=font_xs)

    # Feeder box
    draw_x = 310
    draw.rounded_rectangle([draw_x, by, draw_x+280, by+170], radius=8,
                           fill=(240, 225, 255), outline=PURPLE, width=1)
    draw.text((draw_x+10, by+5), "Feeder Control", fill=PURPLE, font=font_heading)
    details = [
        "CRServo pushes ball into flywheel",
        "Starts at LAUNCH state",
        "Runs until ball leaves sensor",
        "  (confirmed after short delay)",
        "Safety timeout at 3\u00d7 feed time",
        "Then feeder stops, state \u2192 IDLE",
    ]
    for i, t in enumerate(details):
        draw.text((draw_x+10, by+24 + i*18), t, fill=DARK, font=font_xs)

    # Ball detection box
    draw_x = 615
    draw.rounded_rectangle([draw_x, by, draw_x+270, by+170], radius=8,
                           fill=(230, 255, 230), outline=GREEN, width=1)
    draw.text((draw_x+10, by+5), "Ball Detection", fill=GREEN, font=font_heading)
    details = [
        "Color sensor measures distance",
        "Ball present: distance < threshold",
        "  \u2022 Left sensor range: 6 cm",
        "  \u2022 Right sensor range: 7.5 cm",
        "Ball gone = not seen for",
        "  FEED_DELAY seconds",
        "Prevents false \"ball shot\" triggers",
    ]
    for i, t in enumerate(details):
        draw.text((draw_x+10, by+24 + i*18), t, fill=DARK, font=font_xs)

    out = os.path.join(OUTPUT_DIR, "launcher-diagram.jpg")
    img.save(out, "JPEG", quality=95)
    print(f"  launcher-diagram.jpg ({W}x{H})")


if __name__ == "__main__":
    print("Annotating robot mechanism photos...")
    for img_def in ALL_IMAGES:
        annotate(img_def["source"], img_def["output"], img_def["crop"],
                 img_def["annotations"])
    print(f"Done! Created {len(ALL_IMAGES)} annotated images in {OUTPUT_DIR}/")

    print("Generating diagrams...")
    generate_shootall_diagram()
    generate_launcher_diagram()
    print("Done!")