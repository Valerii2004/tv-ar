# TV on Your Wall (AR)

Веб-страница: телевизор в натуральную величину на стене через камеру iPhone (AR Quick Look в Safari, через Google model-viewer 3.5.0).

- `index.html` — страница (размеры 43–85", Samsung The Frame 55/65).
- `models/*.glb` — модели 1:1 (метры), передняя сторона +Z. Пересоздать: `python3 make_models.py`.
- Локально: `python3 -m http.server 8765` → http://localhost:8765 (AR на компьютере не работает).
- На iPhone нужен HTTPS — например GitHub Pages. Открывать в **Safari**.

Сделано Claude Code 2026-12-07 (Antigravity не смог: headless-режим не даёт разрешения на команды).
