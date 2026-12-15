import os, re

path = "build.py"
with open(path, "r", encoding="utf-8") as f:
    code = f.read()

old_slug = """def slugify(filename):
    base = os.path.splitext(filename)[0]
    clean = re.sub(r'[^a-zA-Z0-9\\-_]+', '-', base).strip('-').lower()
    if not clean:
        clean = "post-" + hashlib.md5(base.encode("utf-8")).hexdigest()[:8]
    return clean + ".html\""""

new_slug = """def slugify(filename):
    base = os.path.splitext(filename)[0]
    clean = re.sub(r'[^a-zA-Z0-9\\-]+', '-', base).strip('-').lower()
    if len(clean) < 2:
        clean = "post-" + hashlib.md5(base.encode("utf-8")).hexdigest()[:8]
    return clean + ".html\""""

if old_slug in code:
    code = code.replace(old_slug, new_slug, 1)

old_imgs = """def get_available_images():
    found = []
    for i in range(1, TOTAL_IMAGES + 1):
        rel = f"images/{i}.webp"
        if os.path.exists(rel):
            found.append(rel)
    return found if found else [f"images/{i}.webp" for i in range(1, TOTAL_IMAGES + 1)]"""

new_imgs = """def get_available_images():
    found = []
    seen = set()
    if os.path.isdir(IMAGES_DIR):
        for root, _, files in os.walk(IMAGES_DIR):
            for fn in sorted(files):
                if fn.lower().endswith((".webp", ".jpg", ".jpeg", ".png")):
                    rel = os.path.join(root, fn).replace("\\\\", "/")
                    if rel.startswith("./"):
                        rel = rel[2:]
                    if rel not in seen:
                        seen.add(rel)
                        found.append(rel)
    if not found:
        for i in range(1, TOTAL_IMAGES + 1):
            rel = f"images/{i}.webp"
            if os.path.exists(rel) and rel not in seen:
                seen.add(rel)
                found.append(rel)
    return found if found else [f"images/{i}.webp" for i in range(1, TOTAL_IMAGES + 1)]"""

if old_imgs in code:
    code = code.replace(old_imgs, new_imgs, 1)

old_assign = """def assign_covers(articles, pool):
    covers = {}
    if not pool:
        return covers
    used_prev = None
    for idx, art in enumerate(articles):
        seed = int(hashlib.md5(art["slug"].encode("utf-8")).hexdigest()[:8], 16)
        pick_idx = (idx * 41 + (seed % len(pool))) % len(pool)
        chosen = pool[pick_idx]
        if chosen == used_prev and len(pool) > 1:
            chosen = pool[(pick_idx + 1) % len(pool)]
        covers[art["slug"]] = chosen
        used_prev = chosen
    return covers"""

new_assign = """def assign_covers(articles, pool):
    covers = {}
    if not pool:
        return covers
    shuffled = list(pool)
    import random
    random.Random("kr-guide-cover-order-v2").shuffle(shuffled)
    recent = []
    window = min(6, max(1, len(shuffled) - 1))
    for idx, art in enumerate(articles):
        seed = int(hashlib.md5(art["slug"].encode("utf-8")).hexdigest()[:8], 16)
        start_pos = (idx + seed) % len(shuffled)
        chosen = None
        for offset in range(len(shuffled)):
            cand = shuffled[(start_pos + offset) % len(shuffled)]
            if cand not in recent:
                chosen = cand
                break
        if chosen is None:
            chosen = shuffled[start_pos]
        covers[art["slug"]] = chosen
        recent.append(chosen)
        if len(recent) > window:
            recent.pop(0)
    return covers"""

if old_assign in code:
    code = code.replace(old_assign, new_assign, 1)

with open(path, "w", encoding="utf-8") as f:
    f.write(code)
print("PATCHED_OK")
