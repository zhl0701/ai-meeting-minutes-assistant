/**
 * build.js — Demo 构建脚本
 * 读取 demo-data/ 下的 JSON 数据文件，注入到 template.html 的占位符中，
 * 生成自包含的 demo.html（无需网络、无需服务器、双击即可运行）。
 *
 * 用法: node build.js
 */

const fs = require('fs');
const path = require('path');

const DATA_DIR = path.join(__dirname, 'demo-data');
const TEMPLATE = path.join(__dirname, 'template.html');
const OUTPUT = path.join(__dirname, 'demo.html');

// 占位符 → JSON 文件名 映射
const SLOTS = {
  '__S001_MEETING__':       's001_meeting.json',
  '__S001_GEN_V14__':       's001_generated_v14.json',
  '__S001_EVAL_V14__':      's001_eval_v14.json',
  '__S004_MEETING__':       's004_meeting.json',
  '__S004_GEN_V13__':       's004_generated_v13.json',
  '__S004_GEN_V14__':       's004_generated_v14.json',
  '__S004_EVAL_V13__':      's004_eval_v13.json',
  '__S004_EVAL_V14__':      's004_eval_v14.json',
  '__S004_DIAGNOSIS__':     's004_diagnosis.json',
  '__BC1_CHANGELOG__':      'bc1_changelog.json',
  '__BATCH_SUMMARY__':      'batch_summary.json',
  '__BATCH_SUMMARY_V13__':  'batch_summary_v13.json',
};

// 读取模板
console.log('Reading template...');
let html = fs.readFileSync(TEMPLATE, 'utf-8');

// 逐个替换占位符
let replaced = 0;
let missing = [];

for (const [placeholder, filename] of Object.entries(SLOTS)) {
  const filepath = path.join(DATA_DIR, filename);
  if (!fs.existsSync(filepath)) {
    missing.push(filename);
    console.warn(`  ⚠ Missing: ${filename}`);
    continue;
  }
  const data = fs.readFileSync(filepath, 'utf-8');
  // 直接将 JSON 字符串嵌入（JSON 本身在 <script> 标签内是安全的，
  // 只要 JSON 不包含 "</script>" —— 我们的数据不包含）
  if (html.includes(placeholder)) {
    html = html.replace(placeholder, data);
    replaced++;
  } else {
    console.warn(`  ⚠ Placeholder not found in template: ${placeholder}`);
  }
}

if (missing.length > 0) {
  console.error(`ERROR: ${missing.length} data files missing. Aborting.`);
  process.exit(1);
}

// 检查是否有未替换的占位符
const remaining = html.match(/__[A-Z_0-9]+__/g);
if (remaining) {
  console.warn(`  ⚠ Unreplaced placeholders: ${remaining.join(', ')}`);
}

// 写入输出
fs.writeFileSync(OUTPUT, html, 'utf-8');
const sizeKb = (fs.statSync(OUTPUT).size / 1024).toFixed(1);
console.log(`Done: ${OUTPUT} (${replaced}/${Object.keys(SLOTS).length} slots, ${sizeKb} KB)`);
