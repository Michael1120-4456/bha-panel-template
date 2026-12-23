#!/usr/bin/env bash
# BHA Panel Template — 部署脚本（备份优先、默认只预览）
# 在 HA 宿主机（或能访问 /config/www 的机器）执行：
#   bash deploy.sh                 # 预览计划，不写任何文件
#   bash deploy.sh --apply         # 备份现有同名文件后部署前端
#   bash deploy.sh --apply --dashboard --restart   # 同时挂载总览 iframe 并重启 HA
set -euo pipefail

SRC_DIR="$(cd "$(dirname "$0")" && pwd)"
TARGET_DIR="${BHA_TARGET_DIR:-/config/www}"
HA_DATA_DIR="${BHA_HA_DATA_DIR:-/config}"
APPLY=0; DASHBOARD=0; RESTART=0; EXAMPLE_DATA=0
TS="$(date +%Y%m%d-%H%M%S)"; VER="$(date +%s)"

FILES=(bha_panel.html ha_map.html bha_config.js)
usage(){ cat <<'EOF'
用法: bash deploy.sh [选项]
  --apply            实际写入（默认仅预览）
  --dashboard        更新 .storage/lovelace 的 iframe 卡片（带备份）
  --restart          部署后执行 docker restart homeassistant
  --with-example-data 将 bha_data.example.json 复制为 bha_data.json（无真实数据时用）
  -h, --help         显示帮助
环境变量: BHA_TARGET_DIR (默认 /config/www), BHA_HA_DATA_DIR (默认 /config)
EOF
}

for arg in "$@"; do
  case "$arg" in
    --apply) APPLY=1 ;;
    --dashboard) DASHBOARD=1 ;;
    --restart) RESTART=1 ;;
    --with-example-data) EXAMPLE_DATA=1 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "未知参数: $arg" >&2; usage; exit 2 ;;
  esac
done

echo "=== BHA Panel 部署计划 ==="
echo "源目录: $SRC_DIR"
echo "目标目录: $TARGET_DIR"
echo "模式: $([ $APPLY -eq 1 ] && echo APPLY || echo DRY-RUN)"

for f in "${FILES[@]}"; do
  [ -f "$SRC_DIR/$f" ] || { echo "缺少源文件: $f" >&2; exit 1; }
  if [ -f "$TARGET_DIR/$f" ]; then
    echo "  [备份+覆盖] $f -> $TARGET_DIR/$f.bak-$TS"
  else
    echo "  [新增]      $f -> $TARGET_DIR/$f"
  fi
done

if [ $EXAMPLE_DATA -eq 1 ]; then
  echo "  [示例数据]  bha_data.example.json -> $TARGET_DIR/bha_data.json（仅当目标不存在）"
fi
if [ $DASHBOARD -eq 1 ]; then
  echo "  [总览卡片]  $HA_DATA_DIR/.storage/lovelace -> iframe /local/bha_panel.html?v=$VER（带备份）"
fi
if [ $RESTART -eq 1 ]; then
  echo "  [重启]      docker restart homeassistant"
fi

[ $APPLY -eq 1 ] || { echo "预览完成，未写入。加 --apply 执行。"; exit 0; }

mkdir -p "$TARGET_DIR"
for f in "${FILES[@]}"; do
  if [ -f "$TARGET_DIR/$f" ]; then cp -p "$TARGET_DIR/$f" "$TARGET_DIR/$f.bak-$TS"; fi
  cp "$SRC_DIR/$f" "$TARGET_DIR/$f"
  chmod 644 "$TARGET_DIR/$f"
done

if [ $EXAMPLE_DATA -eq 1 ] && [ ! -f "$TARGET_DIR/bha_data.json" ]; then
  cp "$SRC_DIR/bha_data.example.json" "$TARGET_DIR/bha_data.json"
  chmod 644 "$TARGET_DIR/bha_data.json"
fi

if [ $DASHBOARD -eq 1 ]; then
  LF="$HA_DATA_DIR/.storage/lovelace"
  [ -f "$LF" ] || { echo "找不到 $LF，请先在 HA 里打开一次总览" >&2; exit 1; }
  cp -p "$LF" "$LF.bak-$TS"
  python3 - "$LF" "$VER" <<'PY'
import json, sys
p, ver = sys.argv[1], sys.argv[2]
d = json.load(open(p, encoding='utf-8'))
views = d.setdefault('data', {}).setdefault('config', {}).setdefault('views', [])
if not views:
    views.append({'title': '总览', 'path': 'lovelace', 'icon': 'mdi:view-dashboard', 'panel': True, 'cards': []})
cards = views[0].setdefault('cards', [])
iframe = {'type': 'iframe', 'url': '/local/bha_panel.html?v=' + ver}
for c in cards:
    if c.get('type') == 'iframe' and '/local/bha_panel.html' in c.get('url', ''):
        c.update(iframe)
        break
else:
    cards.insert(0, iframe)
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
PY
fi

if [ $RESTART -eq 1 ]; then
  docker restart homeassistant
fi

echo "=== 部署完成（备份后缀 $TS）==="
echo "访问: http://<HA_HOST>:8123/lovelace/0"
