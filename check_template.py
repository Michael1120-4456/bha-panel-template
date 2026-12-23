#!/usr/bin/env python3
"""BHA Panel Template 自检：脱敏 / 数据契约 / 语法。零外部依赖。"""
import json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
# 真实家庭信息黑名单（上架公开仓库前必须为零命中）
BLACKLIST = [
    '李麥克', '李麦克', '雅居樂', '雅居乐', '中山三鄉', '中山三乡', '三鄉鎮', '三乡镇',
    '儿童房', '儿童房(网关)', '主卧', '二楼', '极空间', 'Z4', 'Redmi AX6S', 'AX6S',
    'AX3000T', '小米17', '自由自在', 'POPO', 'TOPO Lee', 'ShellClash', 'Macvlan',
    '0320270043554195', '0320270335751543', '192.168.6.', '192.168.1.2',
    '22.342939', '113.458990', 'PikPak', 'MiBuddy', 'Oh My Sage', 'WorkBuddy',
    'kafree', 'OpenClash', 'Redmi MAX', 'narwa',
]
TEXT_FILES = ['bha_panel.html', 'ha_map.html', 'bha_config.js',
              'bha_data.example.json', 'deploy.sh', 'README.md', 'LICENSE']
REQUIRED_JSON = [
    'updated', 'weather.temp', 'weather.humidity', 'weather.cond', 'weather.pressure',
    'indoor.temp', 'indoor.humidity', 'ha.available', 'ha.total', 'ha.unavailable',
    'ha.unknown', 'devices', 'nas.containers', 'nas.load', 'nas.mem_total_gb',
    'nas.mem_avail_gb', 'nas.disk_total_gb', 'nas.disk_free_gb',
    'network.ax6s.model', 'network.ax6s.ssids', 'network.mesh',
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
        for kw in BLACKLIST:
            for m in re.finditer(re.escape(kw), s):
                line = s[:m.start()].count('\n') + 1
                findings.append(f'PRIVACY {fn}:{line} 命中 {kw!r}')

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
