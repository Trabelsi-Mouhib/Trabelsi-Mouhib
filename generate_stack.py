import io
import math
import os
import requests
from PIL import Image, ImageDraw, ImageFont

os.makedirs("assets", exist_ok=True)

# Catégories organisées comme demandé
CATEGORIES = [
    ("Programming Languages", [
        ("HTML5", "https://img.icons8.com/color/96/html-5--v1.png"),
        ("CSS3", "https://img.icons8.com/color/96/css3.png"),
        ("JavaScript", "https://img.icons8.com/color/96/javascript--v1.png"),
        ("C", "https://img.icons8.com/color/96/c-programming.png"),
        ("C++", "https://img.icons8.com/color/96/c-plus-plus-logo.png"),
        ("PHP", "https://img.icons8.com/officel/96/php-logo.png"),
        ("Python", "https://img.icons8.com/color/96/python--v1.png"),
        ("Bash", "https://img.icons8.com/color/96/bash.png"),
    ]),
    ("Frameworks & Libraries", [
        ("React", "https://img.icons8.com/color/96/react-native.png"),
        ("React Native", "https://img.icons8.com/nolan/96/react-native.png"),
        ("Django", "https://img.icons8.com/color/96/django.png"),
        ("Flask", "https://img.icons8.com/nolan/96/flask.png"),
    ]),
    ("Tools & Technologies", [
        ("Linux", "https://img.icons8.com/color/96/linux--v1.png"),
        ("Git", "https://img.icons8.com/color/96/git.png"),
        ("GitHub", "https://img.icons8.com/fluency/96/github.png"),
        ("GitLab", "https://img.icons8.com/color/96/gitlab.png"),
        ("Docker", "https://img.icons8.com/color/96/docker.png"),
        ("Kubernetes", "https://img.icons8.com/color/96/kubernetes.png"),
        ("n8n", "https://img.icons8.com/color/96/workflow.png"),
        ("Postman", "https://img.icons8.com/dusk/96/postman-api.png"),
        ("Oracle", "https://img.icons8.com/color/96/oracle-logo.png"),
        ("Wazuh", "./assets/wazuh.png"),
        ("Packet Tracer", "./assets/cisco-packet-tracer.png"),
    ]),
]

# Paramètres visuels (FOND BLANC)
WIDTH, HEIGHT = 920, 560
BG_COLOR = (255, 255, 255, 255)    # Blanc pur
CARD_BG = (248, 250, 252, 255)     # Gris très léger pour les cartes
BORDER_COLOR = (255, 42, 42, 200)  # Bordure rouge néon
TEXT_COLOR = (30, 41, 59, 255)     # Noir/gris foncé lisible
TITLE_COLOR = (200, 20, 20, 255)   # Rouge foncé pour les titres
ICON_SIZE = 44
COLS = 8
FRAMES = 40
DURATION_MS = 60

try:
    font_label = ImageFont.truetype("arial.ttf", 12)
    font_title = ImageFont.truetype("arialbd.ttf", 16)
except Exception:
    font_label = ImageFont.load_default()
    font_title = ImageFont.load_default()

def load_icon(path_or_url):
    try:
        if path_or_url.startswith("http"):
            r = requests.get(path_or_url, timeout=10)
            r.raise_for_status()
            img = Image.open(io.BytesIO(r.content)).convert("RGBA")
        else:
            img = Image.open(path_or_url).convert("RGBA")
        img.thumbnail((ICON_SIZE, ICON_SIZE), Image.Resampling.LANCZOS)
        return img
    except Exception as e:
        print(f"Logo ignoré ({path_or_url}): {e}")
        return Image.new("RGBA", (ICON_SIZE, ICON_SIZE), (0, 0, 0, 0))

print("Téléchargement et préparation des logos par catégorie...")
loaded_categories = []
for cat_title, items in CATEGORIES:
    loaded_items = [(name, load_icon(src)) for name, src in items]
    loaded_categories.append((cat_title, loaded_items))

cell_w = 108
cell_h = 102
start_x = 32

frames = []
for f in range(FRAMES):
    t = (2 * math.pi * f) / FRAMES
    canvas = Image.new("RGBA", (WIDTH, HEIGHT), BG_COLOR)
    draw = ImageDraw.Draw(canvas)

    cur_y = 22
    for cat_idx, (cat_title, items) in enumerate(loaded_categories):
        # Titre de la catégorie
        draw.text((34, cur_y), f">_ {cat_title}", fill=TITLE_COLOR, font=font_title)
        draw.line([(34, cur_y + 24), (WIDTH - 34, cur_y + 24)], fill=(226, 232, 240, 255), width=1)
        cur_y += 38

        total_rows = math.ceil(len(items) / COLS)
        for idx, (name, icon) in enumerate(items):
            row = idx // COLS
            col = idx % COLS

            # Centrer les lignes incomplètes
            items_in_row = len(items) - row * COLS if row == total_rows - 1 else COLS
            row_offset_x = ((COLS - items_in_row) * cell_w) // 2 if items_in_row < COLS else 0

            # Effet de flottement en vague
            phase = t + (col * 0.55) + (row * 0.8) + (cat_idx * 1.1)
            float_y = int(math.sin(phase) * 6)

            x = start_x + row_offset_x + col * cell_w
            y = cur_y + row * cell_h + float_y

            # Carte claire à bordure rouge
            draw.rounded_rectangle(
                [x, y, x + 94, y + 84],
                radius=10,
                fill=CARD_BG,
                outline=BORDER_COLOR,
                width=1,
            )

            # Logo centré
            ix = x + (94 - icon.width) // 2
            iy = y + 9 + (ICON_SIZE - icon.height) // 2
            canvas.paste(icon, (ix, iy), icon)

            # Nom juste en dessous
            bbox = draw.textbbox((0, 0), name, font=font_label)
            tw = bbox[2] - bbox[0]
            tx = x + (94 - tw) // 2
            draw.text((tx, y + 61), name, fill=TEXT_COLOR, font=font_label)

        cur_y += total_rows * cell_h + 18

    frames.append(canvas.convert("P", palette=Image.Palette.ADAPTIVE))

output_path = "assets/stack-animated.gif"
frames[0].save(
    output_path,
    save_all=True,
    append_images=frames[1:],
    duration=DURATION_MS,
    loop=0,
    optimize=True,
)
print(f"GIF généré avec succès : {output_path}")