"""Print the posting notes for one episode: per-platform caption with hashtags, cover, best times (markdown).

  python tools/caption.py episodes/0003.json en
"""
import json
import re
import sys
from pathlib import Path

ep = json.loads(Path(sys.argv[1]).read_text())
lang = sys.argv[2]
pt = lang == "pt"
title = ep["title"][lang]
desc = ep["description"][lang]
hook = ep["hook"][lang]

# hashtags: the episode's own first, then by theme, then the channel's base set (max 5: more looks spammy and
# Instagram caps them)
THEME = {
    "en": {"gym": ["#gymhumor", "#gym"], "money": ["#broke", "#moneymemes"], "adult": ["#adulting", "#relatable"]},
    "pt": {"gym": ["#academia", "#humor"], "money": ["#dinheiro", "#humor"], "adult": ["#vidaadulta", "#humor"]},
}
BASE = {"en": ["#animation", "#funny", "#3danimation", "#comedy"], "pt": ["#animação", "#humor", "#engraçado"]}
own = re.findall(r"#\w+", desc + " " + title)
themes = [t.split(":", 1)[1] for t in ep.get("tags", []) if t.startswith("theme:")]
tags = []
for h in own + [h for th in themes for h in THEME[lang].get(th, [])] + BASE[lang]:
    if h.lower() != "#shorts" and h.lower() not in [x.lower() for x in tags]:
        tags.append(h)
tags = tags[:5]
clean_title = re.sub(r"\s*#\w+", "", title).strip()
clean_desc = re.sub(r"\s*#\w+", "", desc).strip()
line = " ".join(tags)

print(f"# {ep['id']} · {clean_title}\n")
if pt:
    print("Tudo pronto para postar: vídeo (`.mp4`, já com legendas na tela), capa (`_cover.jpg`) e textos abaixo.\n")
    print("## YouTube Shorts (canal em português)")
    print(f"**Título:**\n```\n{clean_title} #shorts\n```")
    print(f"**Descrição:**\n```\n{clean_desc}\n\n{line} #shorts\n```")
    print("Categoria: Comédia. Capa: `_cover.jpg` (no app: editar → miniatura, ou escolha o quadro do gancho).\n")
    print("## Quando postar (horário de Brasília)")
    print("- Dias de semana: **19:00** · fim de semana: **12:00** (pico no Brasil: noite, 19–22h)")
    print("- Detalhes e fontes: `knowledge/posting_times.md`")
else:
    print("Everything to post: the video (`.mp4`, captions already burned in), the cover (`_cover.jpg`) and the texts below.\n")
    print("## TikTok (Personal account)")
    print(f"```\n{clean_title} 😂 {hook}\n\n{line}\n```")
    print("Tick \"AI-generated content\". Add a trending sound at 5–10 % volume. Cover: pick the hook frame or upload `_cover.jpg`.\n")
    print("## Instagram Reels")
    print(f"```\n{clean_title} — {clean_desc}\n\n{line}\n```")
    print("Edit cover → Add from camera roll → `_cover.jpg`. Trending sound at low volume. Share to feed: on.\n")
    print("## YouTube Shorts (English channel)")
    print(f"**Title:**\n```\n{clean_title} #shorts\n```")
    print(f"**Description:**\n```\n{clean_desc}\n\n{line} #shorts\n```")
    print("Category: Comedy.\n")
    print("## When to post (Brasília time · US audience)")
    print("| | Weekdays | Weekend |")
    print("|---|---|---|")
    print("| Instagram Reels | **15:00** | 13:00 |")
    print("| TikTok | **19:00** | 11:00 |")
    print("| YouTube Shorts | **20:00** | 18:00 |")
    print("\nFrom mid-March (US daylight saving) post 1 h earlier. Sources: `knowledge/posting_times.md`.")
