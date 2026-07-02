#!/usr/bin/env python3
"""NoBorder: 近代的（ダークテック）家具のドット絵を生成する。
チャコール×シアン発光。16px基準（タイル=16px）。
出力: /tmp/modern-furniture/<ID>.png と プレビュー合成 preview.png
"""
from PIL import Image
import os

OUT = "/tmp/modern-furniture"
os.makedirs(OUT, exist_ok=True)

# ── ダークテック・パレット ─────────────────────────────
T   = (0, 0, 0, 0)            # 透明
D2  = (12, 19, 30, 255)       # 影（最暗）
D1  = (26, 36, 51, 255)       # 本体ダーク #1A2433
MID = (44, 58, 79, 255)       # 本体ハイライト
MET = (96, 112, 134, 255)     # 金属（脚/ベース）
MET2= (62, 74, 92, 255)       # 金属影
CY  = (24, 230, 255, 255)     # シアン発光 #18E6FF
CYD = (16, 120, 150, 255)     # シアン暗
WH  = (234, 242, 255, 255)    # ハイライト白


def grid(w, h):
    return [[T for _ in range(w)] for _ in range(h)]


def save(px, name):
    h = len(px); w = len(px[0])
    im = Image.new("RGBA", (w, h))
    for y in range(h):
        for x in range(w):
            im.putpixel((x, y), px[y][x])
    im.save(os.path.join(OUT, name))
    return im


def rect(px, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= y < len(px) and 0 <= x < len(px[0]):
                px[y][x] = c


# ── MODERN_CHAIR_FRONT (16x32) 正面：ハイバックのオフィスチェア ──
def chair_front():
    p = grid(16, 32)
    # ヘッドレスト/背もたれ（角丸の縦長）
    rect(p, 4, 4, 11, 19, D1)          # 背もたれ本体
    rect(p, 4, 4, 11, 5, D2)           # 上端の影で角丸感
    p[4][4] = T; p[4][11] = T; p[5][4] = T; p[5][11] = T  # 角を落とす
    rect(p, 5, 6, 10, 8, MID)          # 上部ハイライト
    rect(p, 7, 6, 8, 18, CY)           # 中央のシアン発光ライン
    p[6][7] = WH; p[6][8] = WH         # 発光のてっぺん
    rect(p, 4, 18, 11, 19, D2)         # 背もたれ下端の影
    # アームレスト
    rect(p, 2, 18, 3, 20, MID); rect(p, 12, 18, 13, 20, MID)
    rect(p, 2, 20, 3, 20, D2); rect(p, 12, 20, 13, 20, D2)
    # 座面
    rect(p, 3, 20, 12, 23, D1)
    rect(p, 3, 20, 12, 20, MID)        # 座面前の明部
    rect(p, 3, 23, 12, 23, CYD)        # 座面前端のシアン
    # ガスシリンダー（中央ポスト）
    rect(p, 7, 24, 8, 27, MET2)
    p[24][7] = MET
    # 5本脚ベース＋キャスター
    rect(p, 7, 28, 8, 28, MET)
    rect(p, 2, 29, 13, 29, MET2)       # 脚の広がり
    rect(p, 1, 30, 2, 31, MET); rect(p, 14, 30, 15, 31, MET)   # 端のキャスター
    rect(p, 4, 30, 5, 31, MET); rect(p, 11, 30, 12, 31, MET)
    rect(p, 7, 30, 8, 31, MET)
    return p


# ── MODERN_CHAIR_BACK (16x32) 背面 ──
def chair_back():
    p = grid(16, 32)
    rect(p, 4, 4, 11, 19, D2)          # 背面は暗め
    p[4][4] = T; p[4][11] = T; p[5][4] = T; p[5][11] = T
    rect(p, 5, 6, 10, 17, D1)
    rect(p, 6, 7, 9, 9, MID)           # メッシュ風の明部
    rect(p, 7, 11, 8, 16, CYD)         # 背面中央うっすらシアン
    rect(p, 2, 18, 3, 20, MET2); rect(p, 12, 18, 13, 20, MET2)
    rect(p, 7, 24, 8, 27, MET2)
    rect(p, 2, 29, 13, 29, MET2)
    rect(p, 1, 30, 2, 31, MET); rect(p, 14, 30, 15, 31, MET)
    rect(p, 4, 30, 5, 31, MET); rect(p, 11, 30, 12, 31, MET)
    rect(p, 7, 30, 8, 31, MET)
    return p


# ── MODERN_CHAIR_SIDE (16x32) 横向き ──
def chair_side():
    p = grid(16, 32)
    # 背もたれ（右側に立つ）
    rect(p, 9, 4, 12, 21, D1)
    rect(p, 9, 4, 12, 5, D2); p[4][9] = T; p[4][12] = T
    rect(p, 10, 6, 11, 19, CY)         # シアンライン（横から見た背の芯）
    p[6][10] = WH
    # 座面（前に張り出す）
    rect(p, 3, 20, 11, 23, D1)
    rect(p, 3, 20, 11, 20, MID)
    rect(p, 3, 23, 11, 23, CYD)
    # ポスト＋ベース
    rect(p, 7, 24, 8, 27, MET2)
    rect(p, 3, 29, 12, 29, MET2)
    rect(p, 2, 30, 3, 31, MET); rect(p, 12, 30, 13, 31, MET); rect(p, 7, 30, 8, 31, MET)
    return p


# ── MODERN_DESK_FRONT (48x32) スリムな黒デスク＋シアン縁 ──
def desk_front():
    p = grid(48, 32)
    # 天板
    rect(p, 1, 10, 46, 16, D1)
    rect(p, 1, 10, 46, 10, MID)        # 天板上面の明
    rect(p, 1, 16, 46, 17, D2)         # 天板下の影
    rect(p, 1, 11, 46, 11, CY)         # 天板前縁のシアン発光ライン
    # 脚（細い金属脚×2 ＋ 中央パネル）
    rect(p, 3, 18, 5, 31, MET2); rect(p, 3, 18, 3, 31, MET)
    rect(p, 42, 18, 44, 31, MET2); rect(p, 44, 18, 44, 31, MET)
    rect(p, 20, 18, 27, 30, D2)        # 中央のモダンなパネル脚
    rect(p, 23, 20, 24, 28, CYD)       # パネルにシアンスリット
    return p


# ── MODERN_PLANT は既存流用。ここではチェア3種＋デスク ──
assets = {
    "MODERN_CHAIR_FRONT.png": chair_front(),
    "MODERN_CHAIR_BACK.png": chair_back(),
    "MODERN_CHAIR_SIDE.png": chair_side(),
    "MODERN_DESK_FRONT.png": desk_front(),
}
ims = {}
for name, px in assets.items():
    ims[name] = save(px, name)
    print("saved", name, ims[name].size)

# ── プレビュー合成（8倍拡大・暗背景・ラベル付き） ──
scale = 9
pad = 14
labels = list(assets.keys())
cellw = max(im.size[0] for im in ims.values()) * scale
cellh = max(im.size[1] for im in ims.values()) * scale
bg = (5, 9, 20, 255)
prev = Image.new("RGBA", (pad + len(labels) * (cellw + pad), cellh + pad * 3), bg)
x = pad
for name in labels:
    im = ims[name]
    big = im.resize((im.size[0] * scale, im.size[1] * scale), Image.NEAREST)
    prev.alpha_composite(big, (x, pad * 2))
    x += cellw + pad
prev.save(os.path.join(OUT, "preview.png"))
print("preview saved:", os.path.join(OUT, "preview.png"), prev.size)
