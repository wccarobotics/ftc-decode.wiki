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
    """Draw a label box with a line pointing to the target."""
    lx, ly = label_pos
    bbox = draw.textbbox((lx, ly), text, font=FONT)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad = 6

    # Background box
    draw.rectangle([lx - pad, ly - pad, lx + tw + pad, ly + th + pad],
                   fill=(0, 0, 0, 180), outline=accent, width=2)
    draw.text((lx, ly), text, fill="white", font=FONT)

    if target_pos:
        targets = target_pos if isinstance(target_pos, list) else [target_pos]
        cx, cy = lx + tw / 2, ly + th / 2
        for tx, ty in targets:
            # Start line from the box edge closest to target
            if abs(tx - cx) > abs(ty - cy):
                start = (lx + tw + pad if tx > cx else lx - pad, cy)
            else:
                start = (cx, ly + th + pad if ty > cy else ly - pad)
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
        {"text": "Intake Roller",  "pos": sc(950, 530, C1),  "target": sc(638, 645, C1)},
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
        {"text": "Flywheel Motor",  "pos": sc(70, 70, C2),   "target": sc(310, 180, C2)},
        {"text": "Flywheel Motor",  "pos": sc(810, 70, C2),  "target": sc(770, 180, C2)},
        {"text": "Flywheel Wheels", "pos": sc(60, 710, C2),  "target": sc(290, 500, C2)},
        {"text": "Center Divider",  "pos": sc(710, 710, C2), "target": sc(570, 420, C2)},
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
        {"text": "Indicator Lights",  "pos": sc(380, 50, C4),  "target": sc(540, 180, C4)},
        {"text": "Pinpoint Odometry", "pos": sc(220, 680, C4), "target": sc(485, 645, C4)},
        {"text": "Battery",           "pos": sc(780, 660, C4), "target": sc(710, 640, C4)},
        {"text": "Mecanum Wheels",    "pos": sc(40, 760, C4),  "target": sc(155, 755, C4)},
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
        {"text": "Color Sensor LED", "pos": sc(100, 400, C6), "target": sc(370, 440, C6)},
        {"text": "Intake Motor",     "pos": sc(350, 100, C6), "target": sc(320, 225, C6)},
        {"text": "Intake Wheels",    "pos": sc(660, 200, C6), "target": sc(620, 320, C6)},
    ],
}

ALL_IMAGES = [IMG1, IMG2, IMG3, IMG4, IMG5, IMG6]

if __name__ == "__main__":
    print("Annotating robot mechanism photos...")
    for img_def in ALL_IMAGES:
        annotate(img_def["source"], img_def["output"], img_def["crop"],
                 img_def["annotations"])
    print(f"Done! Created {len(ALL_IMAGES)} annotated images in {OUTPUT_DIR}/")
