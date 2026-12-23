/*
 * BHA Panel — 集中配置
 * 修改本文件即可适配自己的 HA / NAS / 网络，无需改 bha_panel.html。
 * 部署到 HA /config/www/ 后，通过 /local/bha_config.js 加载。
 */
window.BHA_CONFIG = {
  // === 基本 ===
  title: 'BHA 面板',
  badge: '深色 · 只读',
  dataUrl: '/local/bha_data.json',
  mapUrl: '/local/ha_map.html',
  refreshMs: 60000,

  // === 顶部四卡标签 ===
  labels: {
    weather: '室外天气',
    indoor: '室内温湿度',
    ha: 'HA 实体在线',
    nas: 'NAS 宿主',
    mapTitle: '位置示意图',
    nasTitle: '系统状态',
    coffeeTitle: '咖啡机（可选）',
    presenceTitle: '在家 / 外出',
  },

  // === 可选功能卡（不需要就设为 false）===
  features: {
    coffee: true,
    presence: true,
    map: true,
  },

  // === 地图页参数（同步写入 ha_map.html 或由部署脚本生成）===
  map: {
    title: '位置示意',
    tag: '公开地标示例',
    address: '深圳市南山区粤海街道海德三道1233号 · 小米深圳大厦（公开地标）',
    coord: '22.515952°N, 113.947561°E',
    lat: 22.515952,
    lon: 113.947561,
    zoom: 15,
    label: '小米深圳大厦（示例）',
  },

  // === 拓扑 SVG 配置 ===
  // 坐标基于 viewBox 760×300；edges 在前、nodes 在后。
  // node.dataKey 对应 bha_data.json 的 network.mesh[].name，用于动态状态点与 IP 行。
  topology: {
    title: '家庭网络物理拓扑',
    hint: '正交 · 单上联无环路 · 节点状态随数据更新',
    viewBox: '0 0 760 300',
    edges: [
      { type: 'line', x1: 112, y1: 150, x2: 152, y2: 150, label: 'WAN', lx: 132, ly: 141 },
      { type: 'line', x1: 288, y1: 150, x2: 352, y2: 150, label: 'Lan1', lx: 320, ly: 141 },
      { type: 'line', x1: 472, y1: 150, x2: 488, y2: 150 },
      { type: 'line', x1: 488, y1: 42, x2: 488, y2: 234 },
      { type: 'line', x1: 488, y1: 42, x2: 512, y2: 42 },
      { type: 'line', x1: 488, y1: 106, x2: 512, y2: 106 },
      { type: 'line', x1: 488, y1: 170, x2: 512, y2: 170 },
      { type: 'line', x1: 488, y1: 234, x2: 512, y2: 234 },
      { type: 'line', x1: 220, y1: 200, x2: 220, y2: 224, label: 'Lan2', lx: 248, ly: 215 },
      { type: 'path', d: 'M 264,200 V 212 H 436 V 224', label: 'Lan3', lx: 320, ly: 203 },
    ],
    nodes: [
      { id: 'wan', tag: 'WAN', name: '光猫', line1: '示例 · 请替换', line2: '', x: 16, y: 118, w: 96, h: 64 },
      { id: 'core', tag: 'CORE', name: '主路由', line1: '示例 · 请替换', line2: 'Lan1 · Lan2 · Lan3', x: 152, y: 100, w: 136, h: 100, primary: true },
      { id: 'switch', tag: 'SWITCH', name: '交换机', line1: '单上联 · 无环路', line2: '', x: 352, y: 118, w: 120, h: 64 },
      { id: 'leaf1', tag: '', name: 'Mesh 节点 A', line1: '示例设备', line2: '', dataKey: '示例 Mesh A', x: 512, y: 16, w: 236, h: 52 },
      { id: 'leaf2', tag: '', name: 'Mesh 节点 B', line1: '示例设备', line2: '', dataKey: '示例 Mesh B', x: 512, y: 80, w: 236, h: 52 },
      { id: 'leaf3', tag: 'NAS', name: 'NAS + 旁路由', line1: '容器 / 负载 / 存储', line2: '', x: 512, y: 144, w: 236, h: 52, primary: true },
      { id: 'leaf4', tag: '', name: '有线终端', line1: '示例 · 请替换', line2: '', x: 512, y: 208, w: 236, h: 52 },
      { id: 'leaf5', tag: '', name: 'Mesh 节点 C', line1: '示例设备', line2: '', dataKey: '示例 Mesh C', x: 152, y: 224, w: 208, h: 52 },
      { id: 'leaf6', tag: '', name: '中枢 / IoT', line1: '示例 · 请替换', line2: '', x: 376, y: 224, w: 120, h: 52 },
    ],
  },

  // === 总览状态卡（工具栏式：状态标签 + 分区清晰）===
  summaryCards: [
    { title: '家里网络', status: 'ok', lines: ['路由 / AP / 交换机 · 全绿', '网关有线健康 · Mesh 回程正常'] },
    { title: '网络连通', status: 'warn', lines: ['外网 / 代理出口 · 示例告警', '负责人：请填写 · 下一步：核查出口'] },
    { title: '终端接入', status: 'ok', lines: ['固定设备有线优先', '旁路由 DNS 正常'] },
    { title: '数据链路', status: 'ok', lines: ['采集器每 5 分钟写入数据', '前端每 60 秒只读刷新'] },
    { title: '设备清单', status: 'info', lines: ['按设备类型分组 · 支持搜索/全选/导出', '数据源：bha_data.json'] },
    { title: 'HA 集成', status: 'ok', lines: ['只读观测层 · 无控制按钮', '执行仍由原系统承担'] },
  ],

  alert: ['注意项', '网络连通 · 示例告警', '负责人：请填写', '下一步：按实际情况排查', 'SLA：待定'],

  // === 趋势页说明（纯示例，避免误导）===
  trendNote: '趋势图为示例数据，仅演示布局；接入真实采样后替换。',
};
