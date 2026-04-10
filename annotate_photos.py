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

if __name__ == "__main__":
    print("Annotating robot mechanism photos...")
    for img_def in ALL_IMAGES:
        annotate(img_def["source"], img_def["output"], img_def["crop"],
                 img_def["annotations"])
    print(f"Done! Created {len(ALL_IMAGES)} annotated images in {OUTPUT_DIR}/")
