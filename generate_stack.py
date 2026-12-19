import io
import math
import os
import requests
from PIL import Image, ImageDraw, ImageFont

# Créer le dossier assets s'il n'existe pas
os.makedirs("assets", exist_ok=True)

# Liste de tes technologies (Nom, URL PNG directe ou chemin local)
SKILLS = [
    # Ligne 1 : Langages (8)
    ("HTML5", "https://img.icons8.com/color/96/html-5--v1.png"),
    ("CSS3", "https://img.icons8.com/color/96/css3.png"),
    ("JavaScript", "https://img.icons8.com/color/96/javascript--v1.png"),
    ("C", "https://img.icons8.com/color/96/c-programming.png"),
    ("C++", "https://img.icons8.com/color/96/c-plus-plus-logo.png"),
    ("PHP", "https://img.icons8.com/officel/96/php-logo.png"),
    ("Python", "https://img.icons8.com/color/96/python--v1.png"),
    ("Bash", "https://img.icons8.com/color/96/bash.png"),
    # Ligne 2 : Frameworks & Tools (8)
    ("React", "https://img.icons8.com/color/96/react-native.png"),
    ("React Native", "https://img.icons8.com/nolan/96/react-native.png"),
    ("Django", "https://img.icons8.com/color/96/django.png"),
    ("Flask", "https://img.icons8.com/nolan/96/flask.png"),
    ("Linux", "https://img.icons8.com/color/96/linux--v1.png"),
    ("Git", "https://img.icons8.com/color/96/git.png"),
    ("GitHub", "https://img.icons8.com/fluency/96/github.png"),
    ("GitLab", "https://img.icons8.com/color/96/gitlab.png"),
    # Ligne 3 : Cloud, Security & Networking (7)
    ("Docker", "https://img.icons8.com/color/96/docker.png"),
    ("Kubernetes", "https://img.icons8.com/color/96/kubernetes.png"),
    ("n8n", "https://img.icons8.com/color/96/workflow.png"),
    ("Postman", "https://img.icons8.com/dusk/96/postman-api.png"),
    ("Oracle", "https://img.icons8.com/color/96/oracle-logo.png"),
    ("Wazuh", "./assets/wazuh.png"),
    ("Packet Tracer", "./assets/cisco-packet-tracer.png"),
]

# Paramètres visuels
WIDTH, HEIGHT = 920, 390
BG_COLOR = (13, 17, 23, 255)       # #0d1117
CARD_BG = (22, 27, 34, 255)        # #161b22
BORDER_COLOR = (255, 42, 42, 180)  # Néon rouge
ICON_SIZE = 44
COLS = 8
FRAMES = 40                        # Fluidité de la boucle
DURATION_MS = 60                   # ~16 fps fluide

# Police propre
try:
    font = ImageFont.truetype("arial.ttf", 12)
except Exception:
    font = ImageFont.load_default()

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

print("Téléchargement et préparation des logos...")
loaded_skills = [(name, load_icon(src)) for name, src in SKILLS]

frames = []
for f in range(FRAMES):
    t = (2 * math.pi * f) / FRAMES
    canvas = Image.new("RGBA", (WIDTH, HEIGHT), BG_COLOR)
    draw = ImageDraw.Draw(canvas)

    # Titre en haut
    draw.text((28, 16), ">_ TECH_STACK.SYS // FLOATING", fill=(255, 42, 42, 255), font=font)

    # Dessin des icônes en grille avec effet vague (sinus)
    cell_w = 108
    cell_h = 108
    start_x = 32
    start_y = 52

    for idx, (name, icon) in enumerate(loaded_skills):
        row = idx // COLS
        col = idx % COLS

        # Centrer la dernière ligne si incomplète
        items_in_row = COLS if row < (len(loaded_skills) // COLS) else len(loaded_skills) % COLS
        row_offset_x = ((COLS - items_in_row) * cell_w) // 2 if items_in_row < COLS else 0

        # Mouvement de flottement en vague (chaque icône est décalée)
        phase = t + (col * 0.55) + (row * 0.9)
        float_y = int(math.sin(phase) * 7)

        x = start_x + row_offset_x + col * cell_w
        y = start_y + row * cell_h + float_y

        # Petite carte subtile derrière chaque logo
        draw.rounded_rectangle(
            [x, y, x + 94, y + 86],
            radius=10,
            fill=CARD_BG,
            outline=BORDER_COLOR,
            width=1,
        )

        # Logo centré
        ix = x + (94 - icon.width) // 2
        iy = y + 10 + (ICON_SIZE - icon.height) // 2
        canvas.paste(icon, (ix, iy), icon)

        # Nom juste en dessous
        bbox = draw.textbbox((0, 0), name, font=font)
        tw = bbox[2] - bbox[0]
        tx = x + (94 - tw) // 2
        draw.text((tx, y + 63), name, fill=(230, 237, 243, 255), font=font)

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