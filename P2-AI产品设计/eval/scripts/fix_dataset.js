/** Fix dataset: swap generated_json ↔ reference_json, update notes, reference_status. */
const fs = require("fs");
const path = require("path");

const DATASET_DIR = path.join(
  "d:/AI会议纪要助手/P2-AI产品设计/eval/dataset"
);
const RESULTS_DIR = path.join("d:/AI会议纪要助手/data/results");

const RESULTS_MAP = {
  S001: "短会议1_产品周例会.md",
  S002: "短会议2_技术突发问题排查.md",
  S003: "短会议3_运营活动复盘.md",
  S004: "长会议1_季度产品规划会.md",
  S005: "长会议2_技术架构评审会.md",
  S006: "长会议3_跨部门项目启动会.md",
  S007: "复杂会议1_月度经营分析会.md",
  S008: "复杂会议2_三方协同会.md",
};

const NOTES_REMOVE = {
  S001: ["；owner字段全部使用角色名（前端/后端）而非具体人名，违反Owner强规则"],
  S002: ["；owner使用角色名（运维、后端）"],
  S003: [],
  S004: ["；owner含'赵强/HR'多人共享格式"],
  S005: [],
  S006: [],
  S007: ["；大量行动项deadline为'待补充'—低保真度会议的代表"],
  S008: ["；owner含'运营/产品/技术'多人角色格式"],
};

function extractJsonFromMd(filepath) {
  const content = fs.readFileSync(filepath, "utf-8");
  const match = content.match(/```json\n([\s\S]*?)\n```/);
  if (!match) throw new Error(`No JSON block found in ${filepath}`);
  let jsonStr = match[1];
  // Fix S007 single-quote typo
  jsonStr = jsonStr.replace(
    '"confidence_basis": "陈总明确下达任务\',',
    '"confidence_basis": "陈总明确下达任务",'
  );
  return JSON.parse(jsonStr);
}

function cleanNotes(sampleId, notes) {
  for (const phrase of NOTES_REMOVE[sampleId] || []) {
    notes = notes.replace(phrase, "");
  }
  return notes;
}

for (const [sampleId, mdFilename] of Object.entries(RESULTS_MAP)) {
  console.log(`Processing ${sampleId}...`);

  const filepath = path.join(DATASET_DIR, `${sampleId}.json`);
  const data = JSON.parse(fs.readFileSync(filepath, "utf-8"));

  // Extract model output from data/results/
  const resultsPath = path.join(RESULTS_DIR, mdFilename);
  const modelOutput = extractJsonFromMd(resultsPath);

  // Swap: current generated_json → reference_json
  const userReference = data.generated_json;
  data.generated_json = modelOutput;
  data.reference_json = userReference;

  // Update reference_status
  data.meta.reference_status = "已标注";

  // Clean notes
  const oldNotes = data.meta.notes;
  data.meta.notes = cleanNotes(sampleId, oldNotes);
  if (oldNotes !== data.meta.notes) {
    console.log(`  Notes: "${oldNotes}" -> "${data.meta.notes}"`);
  }

  fs.writeFileSync(filepath, JSON.stringify(data, null, 2) + "\n", "utf-8");
  console.log(`  Done.`);
}

console.log("\nAll 8 samples fixed.");
