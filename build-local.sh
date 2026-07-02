#!/usr/bin/env bash
# ローカル改造版のビルド（本家の `npm run build` は既存テストの型エラーで止まるため、
# 型チェック/lintを飛ばしてバンドラだけを直接回す。dist/ を生成する）。
set -e
cd "$(dirname "$0")"

echo "[1/4] messages生成 (asyncapi)"
npm run asyncapi:generate

echo "[2/4] 拡張バンドル (esbuild --production)"
node esbuild.js --production

echo "[3/4] webviewバンドル (vite)"
( cd webview-ui && npx vite build )

echo "[4/4] 完了。dist 総計: $(find dist -type f | wc -l | tr -d ' ') ファイル"
echo "   拡張: dist/extension.js / webview: dist/webview/"
