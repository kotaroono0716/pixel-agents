#!/usr/bin/env python3
"""既存レイアウトを 1.5倍に拡張 ＋ 机/椅子を新家具に入れ替え ＋ 床をダークテックに。
- 既存家具は位置を保ったまま type を MODERN_* に置換（壊さない）
- 部屋を縦(下)＋右に拡張、床は全面ダークネイビーで統一
出力: /tmp/layout.new.json（確認後に ~/.pixel-agents/layout.json へ）
"""
import json, os, random, string

SRC = "/tmp/layout.backup.json"
OUT = "/tmp/layout.new.json"

WALL, F1, F9, VOID = 0, 1, 9, 255

# 新サイズ
COLS, ROWS = 30, 29
TOPWALL = 10            # 上壁の行（既存と同じ＝既存家具を保てる）
DIV = 10               # 中央仕切りの列（既存と同じ）
RIGHTWALL = 28         # 右壁（19→28に拡張）
BOTTOM = 26            # 床の最下行（20→26に拡張）
DOOR_ROWS = range(14, 18)  # 仕切りの通路

# 色（ダークテック）
C_WALL  = {"h": 214, "s": 30, "b": -100, "c": -55}
C_FLOOR = {"h": 215, "s": 42, "b": -70, "c": -48}   # ダークネイビー
C_CHECK = {"h": 209, "s": 0, "b": -16, "c": -8}     # ラウンジ入口のチェッカー

def uid():
    return "f-" + "".join(random.choices(string.digits, k=13)) + "-" + "".join(
        random.choices(string.ascii_lowercase + string.digits, k=4))

# ── タイル & 色を構築 ───────────────────────────────
tiles = [VOID] * (COLS * ROWS)
colors = [None] * (COLS * ROWS)

def setc(c, r, val, col):
    i = r * COLS + c
    tiles[i] = val
    colors[i] = dict(col) if col else None

for r in range(ROWS):
    for c in range(COLS):
        if r == TOPWALL and c <= RIGHTWALL:
            setc(c, r, WALL, C_WALL)
        elif TOPWALL < r <= BOTTOM:
            if c == 0 or c == RIGHTWALL:
                setc(c, r, WALL, C_WALL)
            elif c == DIV:
                if r in DOOR_ROWS:
                    setc(c, r, F1, C_FLOOR)      # 通路
                else:
                    setc(c, r, WALL, C_WALL)
            elif 1 <= c < RIGHTWALL:
                # ラウンジ最下段はチェッカー入口
                if r >= BOTTOM - 1 and c > DIV:
                    setc(c, r, F9, C_CHECK)
                else:
                    setc(c, r, F1, C_FLOOR)

# ── 家具：既存を型置換して引き継ぎ ───────────────────
src = json.load(open(SRC))

def remap(t):
    base, _, suffix = t.partition(":")
    if base.startswith("WOODEN_CHAIR"):
        base = base.replace("WOODEN_CHAIR", "MODERN_CHAIR")
    elif base == "DESK_FRONT":
        base = "MODERN_DESK_FRONT"
    elif base == "DESK_SIDE":
        base = "MODERN_DESK_FRONT"  # 側面机は無いので前面に
    return base + (":" + suffix if suffix else "")

furniture = []
for f in src["furniture"]:
    nf = {"uid": uid(), "type": remap(f["type"]), "col": f["col"], "row": f["row"]}
    if "color" in f:
        nf["color"] = f["color"]
    furniture.append(nf)

# ── 追加家具（拡張した余白に新家具で配置） ──────────────
def add(t, c, r):
    furniture.append({"uid": uid(), "type": t, "col": c, "row": r})

# 左ワークルームの新スペース（下段 rows 22-24）にモダンデスク+チェア+PC
add("MODERN_DESK_FRONT", 2, 22); add("PC_FRONT_OFF", 3, 22); add("MODERN_CHAIR_FRONT", 3, 24)
add("MODERN_DESK_FRONT", 6, 22); add("PC_FRONT_OFF", 7, 22); add("MODERN_CHAIR_FRONT", 7, 24)
# 右ラウンジの拡張部に観葉植物で余白を埋める
add("PLANT_2", 25, 12); add("PLANT", 26, 23); add("CACTUS", 24, 24)
# 右奥にもう1セット作業席
add("MODERN_DESK_FRONT", 22, 12); add("PC_FRONT_OFF", 23, 12); add("MODERN_CHAIR_FRONT", 23, 14)

out = {
    "version": src.get("version", 1),
    "cols": COLS,
    "rows": ROWS,
    "layoutRevision": src.get("layoutRevision", 0) + 1,
    "tiles": tiles,
    "tileColors": colors,
    "furniture": furniture,
}
json.dump(out, open(OUT, "w"), ensure_ascii=False)

# ── 確認用ASCII ───────────────────────────────
print(f"new size: {COLS}x{ROWS}  furniture: {len(furniture)}")
sym = {WALL: "#", F1: ".", F9: "+", VOID: " "}
for r in range(ROWS):
    print(f"{r:2d} " + "".join(sym.get(tiles[r * COLS + c], "?") for c in range(COLS)))
from collections import Counter
print("furniture type:", dict(Counter(f["type"] for f in furniture)))
