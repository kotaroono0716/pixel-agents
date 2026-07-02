# ローカル改造版 Pixel Agents — インストール手順（手操作）

> 改造版 `noborder.pixel-agents-noborder`（本家とは別ID＝本家アップデートで上書きされない）。
> ビルド済み `.vsix` を Cursor に入れて、本家を無効化するだけ。

## 1. 本家を無効化（二重描画を防ぐ）

1. Cursor左の拡張機能アイコン → 検索に `Pixel Agents`
2. 本家 **Pixel Agents（pablodelucca）** を選び **Disable（無効化）**
   - アンインストールでなく「無効化」でOK。設定/レイアウトはそのまま残る。

## 2. ローカル改造版をインストール

1. `Cmd+Shift+P` → **「Extensions: Install from VSIX...」**
2. このファイルを選ぶ：
   `~/Desktop/AI/tools/pixel-agents-local/pixel-agents-noborder-1.3.0.vsix`
3. 入ったら **「Developer: Reload Window」**（`Cmd+Shift+P`）で再読込

## 3. 確認

- パネルに **Pixel Agents (NoBorder local)** が出る
- 役割フォルダで `claude` を起動：
  ```bash
  cd ~/Desktop/AI/agents/research && claude
  ```
- キャラの上に **「リサーチ担当」**（シアン）が**常時**表示され、待機中でも「Idle」が出ない。
  作業中だけ下に小さく状態が出る。

## 4. 名前・色を後から変える（再ビルド不要）

`~/.pixel-agents/config.json` の `agents` を編集するだけ：

```json
"agents": {
  "research": { "displayName": "リサーチ担当", "color": "#18E6FF" },
  "writer":   { "displayName": "ライター",     "color": "#A7FF3C" },
  "deploy":   { "displayName": "デプロイ担当", "color": "#FF8A3C" },
  "AI":       { "displayName": "クロード（司令塔）", "color": "#EAF2FF" }
}
```

- キー＝フォルダ名（`~/Desktop/AI/agents/<キー>` で起動したときのフォルダ名）。
- 変更後は Reload Window で反映。新しい社員を足すなら `mkdir ~/Desktop/AI/agents/<英字名>` してキーを追加。

## 5. 本家アップデートが来ても安全

- 別IDなので本家更新はこのローカル版に触れません。
- 改造を更新したくなったら、ソースを直して `bash build-local.sh` → 手順2をやり直すだけ。

## 次の改造（予定・このあと順次）

- 🛋 待機中ソファ着席　🎨 キャラのスプライト色分け　🏢 会社ロゴ配置
- いずれも config.json か既存UIで切り替えられる設計にしていきます。
