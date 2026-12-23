#!/usr/bin/env python3
"""BHA Panel Template 自检：脱敏 / 数据契约 / 语法。零外部依赖。"""
import json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
# 通用隐私正则（黑名单不放任何真实家庭字符串，避免反向泄露）
PRIVACY_PATTERNS = {
    'PRIVATE_IP': r'\b(?:192\.168\.\d+\.\d+|10\.\d+\.\d+\.\d+|172\.(?:1[6-9]|2\d|3[01])\.\d+\.\d+)\b',
    'REAL_MAC': r'\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b',
    'LONG_ID': r'\b\d{9,}\b',
    'REAL_COORD': r'\b2[0-4]\.\d{4,}\s*,\s*11[0-5]\.\d{4,}\b',
}
EXAMPLE_MAC = re.compile(r'^00:00:5E:00:53:[0-9A-Fa-f]{2}$')
EXAMPLE_COORD = '22.515952,113.947561'  # 深圳小米大厦公开地标示例
TEXT_FILES = ['bha_panel.html', 'ha_map.html', 'bha_config.js',
              'bha_data.example.json', 'deploy.sh', 'README.md', 'LICENSE']
REQUIRED_JSON = [
    'updated', 'weather.temp', 'weather.humidity', 'weather.cond', 'weather.pressure',
    'indoor.temp', 'indoor.humidity', 'ha.available', 'ha.total', 'ha.unavailable',
    'ha.unknown', 'devices', 'nas.containers', 'nas.load', 'nas.mem_total_gb',
    'nas.mem_avail_gb', 'nas.disk_total_gb', 'nas.disk_free_gb',
    'network.gateway.model', 'network.gateway.ssids', 'network.mesh',
    'network.arp_total', 'network.matched', 'network.assoc',
    'coffee.status', 'coffee.today', 'coffee.month', 'coffee.total',
    'presence.phone', 'presence.tracker',
]
findings = []

def check_privacy():
    for fn in TEXT_FILES:
        p = os.path.join(ROOT, fn)
        if not os.path.isfile(p):
            findings.append(f'MISSING_FILE {fn}'); continue
        s = open(p, encoding='utf-8').read()
        for name, pat in PRIVACY_PATTERNS.items():
            for m in re.finditer(pat, s):
                val = m.group(0)
                if name == 'REAL_MAC' and EXAMPLE_MAC.fullmatch(val):
                    continue
                if name == 'REAL_COORD' and val.replace(' ', '') == EXAMPLE_COORD:
                    continue
                line = s[:m.start()].count('\n') + 1
                findings.append(f'PRIVACY {fn}:{line} {name} {val!r}')

def check_json():
    p = os.path.join(ROOT, 'bha_data.example.json')
    if not os.path.isfile(p): return
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception as e:
        findings.append(f'JSON_INVALID {e}'); return
    for path in REQUIRED_JSON:
        cur = d
        for part in path.split('.'):
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            else:
                findings.append(f'CONTRACT_MISSING {path}')
                break

def check_config():
    p = os.path.join(ROOT, 'bha_config.js')
    if not os.path.isfile(p): return
    s = open(p, encoding='utf-8').read()
    for key in ['title', 'dataUrl', 'mapUrl', 'topology', 'summaryCards', 'features', 'map']:
        if not re.search(r'\b' + key + r'\s*:', s):
            findings.append(f'CONFIG_MISSING {key}')
    for fn in ['bha_panel.html', 'ha_map.html']:
        h = open(os.path.join(ROOT, fn), encoding='utf-8').read()
        if '/local/bha_config.js' not in h:
            findings.append(f'CONFIG_NOT_LOADED {fn}')
    # 拓扑 dataKey 必须能在示例数据 network.mesh[].name 中找到
    ep = os.path.join(ROOT, 'bha_data.example.json')
    if os.path.isfile(ep):
        try:
            mesh = {m['name'] for m in json.load(open(ep, encoding='utf-8'))['network']['mesh']}
            for key in re.findall(r"dataKey:\s*'([^']+)'", s):
                if key not in mesh:
                    findings.append(f'TOPO_DATAKEY_UNMATCHED {key}')
        except Exception:
            pass

def check_syntax():
    for fn, cmd in [
        ('bha_config.js', ['node', '--check', os.path.join(ROOT, 'bha_config.js')]),
        ('deploy.sh', ['bash', '-n', os.path.join(ROOT, 'deploy.sh')]),
    ]:
        if not shutil.which(cmd[0]):
            findings.append(f'SKIP_SYNTAX {fn} ({cmd[0]} 未安装)'); continue
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode: findings.append(f'SYNTAX_FAIL {fn}: {r.stderr.strip()[:200]}')

def check_html():
    for fn in ['bha_panel.html', 'ha_map.html']:
        p = os.path.join(ROOT, fn)
        s = open(p, encoding='utf-8').read()
        for tag in ['html', 'head', 'body', 'script', 'style']:
            if s.count('<' + tag) != s.count('</' + tag + '>'):
                findings.append(f'HTML_UNBALANCED {fn} <{tag}>')
        if '<!DOCTYPE html>' not in s:
            findings.append(f'HTML_NO_DOCTYPE {fn}')

if __name__ == '__main__':
    check_privacy(); check_json(); check_config(); check_syntax(); check_html()
    if findings:
        print('FAIL', len(findings), 'finding(s)')
        for f in findings: print(' -', f)
        sys.exit(1)
    print('PASS 0 finding | 脱敏 / 数据契约 / 语法 / HTML 结构全绿')
