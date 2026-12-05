"""Print the posting notes for one episode: title, caption and per-platform tips (markdown).

  python tools/caption.py episodes/0003.json en
"""
import json
import sys
from pathlib import Path

ep = json.loads(Path(sys.argv[1]).read_text())
lang = sys.argv[2]
title = ep["title"][lang]
desc = ep["description"][lang]
hook = ep["hook"][lang]
pt = lang == "pt"

print(f"# {ep['id']} · {title}\n")
print("**Legenda (copie e cole):**" if pt else "**Caption (copy and paste):**")
print(f"\n```\n{title}\n\n{desc}\n```\n")
print("**Capa:** arquivo `_cover.jpg` desta Release (Instagram: Editar capa → Adicionar da galeria)." if pt else "**Cover:** the `_cover.jpg` file in this Release (Instagram: Edit cover → Add from camera roll).")
print("""
- **YouTube Shorts:** título = primeira linha; descrição = resto.
- **TikTok:** conta Pessoal; marque "conteúdo gerado por IA"; escolha um som em alta com volume baixinho (5–10%).
- **Instagram Reels:** mesma legenda; som em alta baixinho também.
""" if pt else """
- **YouTube Shorts:** title = first line; description = the rest.
- **TikTok:** Personal account; tick "AI-generated content"; add a trending sound at low volume (5–10%).
- **Instagram Reels:** same caption; trending sound at low volume too.
""")
