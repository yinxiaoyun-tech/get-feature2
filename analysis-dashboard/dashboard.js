"use strict";

const $ = (id) => document.getElementById(id);
const number = new Intl.NumberFormat("zh-CN");
const percent = new Intl.NumberFormat("zh-CN", { style: "percent", maximumFractionDigits: 1 });
const nameOrder = new Intl.Collator("zh-CN", { numeric: true });
const PAGE_SIZE = 15;
const UNRECORDED = "__unrecorded__";
const categories = new Map([
  ["feature", "新增特性"], ["performance", "特性优化"], ["bugfix", "修复"],
  ["maintenance", "维护"], ["refactor", "重构"], ["removal", "移除"], ["uncertain", "待复核"],
]);
const gradeOrder = ["低难度", "中难度", "高难度", "待复核"];
const closureOrder = ["已闭环", "适配中", "未闭环"];
const legacyPerformanceScores = new Map([
  ["高收益", 100], ["中收益", 75], ["低收益", 50], ["收益混合", 25], ["无直接收益", 10], ["负收益", 0],
]);
const sortOptions = {
  newest: { key: "mergedAt", label: "合入时间（最新优先）" },
  oldest: { key: "mergedAt", label: "合入时间（最早优先）", ascending: true },
  performance: { key: "performanceScore", label: "性能提升程度" },
  adaptation: { key: "adaptationScore", label: "适配优先级" },
  difficulty: { key: "adaptationDifficulty", label: "适配难度（从低到高）", ascending: true },
};
const defaultSortOrder = ["adaptation", "performance", "newest"];
const sortControls = ["sort-order", "sort-secondary", "sort-tertiary"].map($);
const performanceMetrics = {
  ttft: "TTFT",
  tpot: "TPOT",
  tps_per_device: "TPS（每卡每秒 Token 数）",
  memory: "显存/内存占用",
};
const improvementPercent = new Intl.NumberFormat("zh-CN", {
  style: "percent", signDisplay: "exceptZero", maximumSignificantDigits: 4,
});
const filterLabels = {
  archive: "全部报告",
  "adaptation-priority": "全部评分状态",
  repo: "全部仓库",
  category: "全部分类",
  "feature-type": "全部特性类型",
  platform: "全部平台",
  model: "全部模型",
  status: "全部状态",
  closure: "全部闭环状态",
  grade: "全部难度",
  "performance-grade": "全部收益等级",
};
const defaultFilterMatches = {
  "adaptation-priority": (value) => value === "已评分" || value === "待评估",
  category: (value) => ["feature", "performance"].includes(value),
  closure: (value) => value !== "已闭环",
};
const fields = Object.keys(filterLabels);
const filters = fields.filter((field) => field !== "archive");
const selections = new Map(fields.map((field) => [field, new Set()]));
const menus = new Map();
const featureSides = ["框架侧", "模型侧", "算子侧"];
let reports = [];
let allRecords = [];
let records = [];
let page = 1;
let importRequest = 0;

function element(tag, content = "", className = "") {
  const node = document.createElement(tag);
  node.textContent = content;
  node.className = className;
  return node;
}

function fieldLabel(field, value) {
  if (value === UNRECORDED) return "未记录";
  return field === "category" ? categories.get(value) ?? value : value;
}

function countBy(items, field) {
  const counts = new Map();
  for (const item of items) {
    const value = item[field];
    counts.set(value, (counts.get(value) ?? 0) + 1);
  }
  return counts;
}

function array(value) {
  return Array.isArray(value) ? value : [];
}

function recorded(value) {
  return typeof value === "string" && value ? value : UNRECORDED;
}

function recordedScore(value, maxScore = 100, minScore = 0) {
  return Number.isFinite(value) && value >= minScore && value <= maxScore ? value : null;
}

function timestamp(value) {
  const parsed = typeof value === "string" ? Date.parse(value) : NaN;
  return Number.isFinite(parsed) ? parsed : null;
}

function textValues(values) {
  return array(values).filter((value) => typeof value === "string" && value);
}

function trackingState(analysis) {
  const original = recorded(analysis.status);
  const update = globalThis.analysisDashboardTracking?.[`${analysis.repo}#${analysis.number}`];
  const closure = closureOrder.includes(update?.closure) ? update.closure : "未闭环";
  const closed = closure === "已闭环";
  const eventTime = timestamp(update?.at);
  const reportTime = timestamp(analysis.status_updated_at);
  const useInitial = update?.status === "评估中" && original === "待评估"
    && eventTime !== null && (reportTime === null || eventTime >= reportTime);
  // The sync normalizes active organization stages into the radar's 评估中 state.
  const normalized = recorded(update?.trackingStatus);
  // Actual records carry the organization project's Status and Markdown for every PR.
  const actual = recorded(update?.actualRecord?.status);
  return {
    status: normalized !== UNRECORDED ? normalized
      : actual !== UNRECORDED ? actual
        : useInitial ? update.status : original,
    closure,
  };
}

function normalize(report, record) {
  const analysis = record.analysis;
  const repo = analysis.repo;
  const summary = typeof analysis.reason === "string" ? analysis.reason.trim() : "";
  const category = recorded(analysis.category);
  const grade = recorded(analysis.adaptation?.grade);
  const gradeIndex = gradeOrder.indexOf(grade);
  const performanceGrade = recorded(analysis.performance?.grade);
  const priorityScore = recordedScore(analysis.adaptation_priority?.score, report.priorityMax, report.priorityMin);
  const unscoredPriority = analysis.adaptation_priority?.state === "pending" ? "待评估" : "未评分";
  const { status, closure } = trackingState(analysis);
  const featureTypes = textValues(analysis.feature_types);
  const platform = textValues(analysis.applicable_platforms);
  const model = textValues(analysis.applicable_models);
  const searchTerms = [
    record.title, repo, `#${analysis.number}`, summary, analysis.owner,
    fieldLabel("category", category), fieldLabel("grade", grade), fieldLabel("status", status),
    fieldLabel("performance-grade", performanceGrade),
    featureTypes, platform, model,
    array(analysis.features).map((feature) => feature?.name),
  ].flat().filter(Boolean).join(" ").toLocaleLowerCase();
  return { ...record, archive: report.id, repo, summary, category, grade, status, closure,
    "performance-grade": performanceGrade, "feature-type": featureTypes, platform, model, searchTerms,
    "adaptation-priority": priorityScore === null ? unscoredPriority : "已评分",
    compactPerformance: report.compactPerformance,
    adaptationDifficulty: gradeIndex === -1 ? null : gradeIndex,
    performanceScore: recordedScore(analysis.performance?.score) ?? legacyPerformanceScores.get(performanceGrade) ?? null,
    adaptationScore: priorityScore === null ? null : priorityScore / (report.priorityMax / 10) };
}

function showNotice(message, error = false) {
  $("notice").textContent = message;
  $("notice").hidden = !message;
  $("notice").classList.toggle("error", error);
}

function setMetric(id, value, note) {
  $(`${id}-count`).textContent = value === null ? "—" : number.format(value);
  $(`${id}-note`).textContent = note;
}

function renderMetrics(matches) {
  const total = matches.length;
  const unique = new Set(matches.map((record) => `${record.repo}#${record.analysis.number}`)).size;
  const repos = countBy(matches, "repo").size;
  const categoryCounts = countBy(matches, "category");
  const statusCounts = countBy(matches, "status");
  const tracked = total - (statusCounts.get(UNRECORDED) ?? 0);
  const share = (value) => total ? `占结果的 ${percent.format(value / total)}` : "暂无匹配记录";
  const featureCount = categoryCounts.get("feature") ?? 0;
  const performanceCount = categoryCounts.get("performance") ?? 0;
  const source = `来自 ${number.format(repos)} 个仓库`;
  setMetric("total", total, unique === total ? source : `${number.format(unique)} 个不同 PR · ${source}`);
  setMetric("feature", featureCount, share(featureCount));
  setMetric("performance", performanceCount, share(performanceCount));
  setMetric("pending", tracked ? statusCounts.get("待评估") ?? 0 : null,
    tracked ? `${number.format(tracked)} 条 PR 有追踪状态` : "当前范围暂无追踪状态");
}

function renderBars(field, entries, emptyText) {
  const chart = $(`${field}-chart`);
  if (!entries.length) {
    chart.replaceChildren(element("p", emptyText, "empty-chart"));
    return;
  }
  const maximum = Math.max(...entries.map(([, count]) => count));
  const bars = entries.map(([value, count]) => {
    const label = fieldLabel(field, value);
    const button = element("button", "", "bar-row");
    button.type = "button";
    button.dataset.value = value;
    button.setAttribute("aria-label", `${label}，${number.format(count)} 条 PR，筛选明细`);
    const track = element("span", "", "bar-track");
    const fill = element("span", "", "bar-fill");
    fill.style.width = `${100 * count / maximum}%`;
    track.append(fill);
    button.append(element("span", label, "bar-label"), track, element("span", number.format(count), "bar-count"));
    button.addEventListener("click", () => {
      setFilterSelection(field, [value], !selections.get(field).has(value));
    });
    return button;
  });
  chart.replaceChildren(...bars);
}

function renderOverview() {
  const closure = selections.get("closure");
  const scope = closure.size ? records.filter((record) => closure.has(record.closure)) : records;
  const categoryCounts = countBy(scope, "category");
  const gradeCounts = countBy(scope, "grade");
  gradeCounts.delete(UNRECORDED);
  const gradeEntries = [
    ...gradeOrder.filter((grade) => gradeCounts.has(grade)),
    ...Array.from(gradeCounts.keys()).filter((grade) => !gradeOrder.includes(grade)).sort(nameOrder.compare),
  ].map((grade) => [grade, gradeCounts.get(grade)]);
  const graded = gradeEntries.reduce((sum, [, count]) => sum + count, 0);
  $("category-note").textContent = `范围共 ${number.format(scope.length)} 条`;
  $("grade-note").textContent = `${number.format(graded)} 条已分级`;
  const categoryEntries = Array.from(categoryCounts).sort((a, b) => b[1] - a[1]);
  renderBars("category", categoryEntries, "当前范围暂无 PR。");
  renderBars("grade", gradeEntries, "当前范围暂无适配分级。");
}

function filterValues(record, field) {
  const value = record[field];
  if (!Array.isArray(value)) return [value];
  return value.length ? value : [UNRECORDED];
}

function filterOption(label, value) {
  return { label, values: [value] };
}

function filterGroup(label, children, expanded = false) {
  return { label, children, values: children.flatMap((child) => child.values), expanded };
}

function featureTypeOptions(values) {
  const sides = new Map();
  const other = [];
  for (const value of values) {
    // A spaced slash separates levels. Slashes in MoE/FFN and Router/门控 belong to the names.
    const parts = value.match(/^([^：:]+)[：:]\s*(.+?)\s+\/\s+(.+)$/);
    if (!parts) {
      other.push(filterOption(fieldLabel("feature-type", value), value));
      continue;
    }
    const [side, primary, secondary] = parts.slice(1).map((part) => part.trim());
    if (!sides.has(side)) sides.set(side, new Map());
    const groups = sides.get(side);
    if (!groups.has(primary)) groups.set(primary, []);
    groups.get(primary).push(filterOption(secondary, value));
  }

  const orderedSides = [...featureSides.filter((side) => sides.has(side)),
    ...Array.from(sides.keys()).filter((side) => !featureSides.includes(side)).sort(nameOrder.compare)];
  return [
    ...orderedSides.map((side) => filterGroup(side,
      Array.from(sides.get(side), ([primary, options]) => filterGroup(primary, options)))),
    ...other,
  ];
}

function modelOptions(values) {
  const families = new Map();
  const standalone = new Set();
  for (const value of values) {
    const parts = value.split(" / ");
    if (parts.length === 2 && parts.every(Boolean)) {
      const [family, model] = parts;
      if (!families.has(family)) families.set(family, []);
      families.get(family).push(filterOption(model, value));
    } else {
      standalone.add(value);
    }
  }

  const options = Array.from(standalone).filter((value) => !families.has(value))
    .map((value) => filterOption(fieldLabel("model", value), value));
  for (const [family, models] of families) {
    const group = filterGroup(family, models);
    if (standalone.has(family)) {
      group.values.unshift(family);
      group.ownValue = family;
    }
    options.push(group);
  }
  return options.sort((a, b) => nameOrder.compare(a.label, b.label));
}

function selectedLabels(options, selected) {
  return options.flatMap((option) => {
    if (option.values.every((value) => selected.has(value))) return [option.label];
    const children = option.children ? selectedLabels(option.children, selected) : [];
    if (option.ownValue && selected.has(option.ownValue)) children.unshift(`${option.label}（系列级）`);
    return children;
  });
}

function syncFilterMenu(field) {
  const { display, options, checkboxes } = menus.get(field);
  const selected = selections.get(field);
  for (const { checkbox, values } of checkboxes) {
    const selectedCount = values.filter((value) => selected.has(value)).length;
    checkbox.checked = selectedCount === values.length;
    checkbox.indeterminate = selectedCount > 0 && !checkbox.checked;
  }
  const labels = selectedLabels(options, selected);
  display.textContent = labels.length < 2 ? labels[0] || filterLabels[field] : `已选 ${number.format(labels.length)} 项`;
  display.title = labels.length ? labels.join("、") : filterLabels[field];
}

function updateFilter(field) {
  syncFilterMenu(field);
  if (field === "archive") renderArchive();
  else {
    if (field === "closure") renderOverview();
    applyFilters();
  }
}

function setFilterSelection(field, values, checked) {
  const selected = selections.get(field);
  for (const value of values) {
    if (checked) selected.add(value);
    else selected.delete(value);
  }
  updateFilter(field);
}

function renderFilterOption(field, option, checkboxes) {
  const node = element("li", "", "filter-option");
  const row = element("div", "", "filter-option-row");
  const label = element("label", "", "filter-checkbox");
  const checkbox = element("input");
  checkbox.type = "checkbox";
  label.append(checkbox, element("span", option.label));
  checkboxes.push({ checkbox, values: option.values });
  checkbox.addEventListener("change", () => setFilterSelection(field, option.values, checkbox.checked));
  row.append(label);
  node.append(row);

  if (option.children) {
    const children = element("ul", "", "filter-children");
    children.append(...option.children.map((child) => renderFilterOption(field, child, checkboxes)));
    const toggle = element("button", "", "tree-toggle");
    toggle.type = "button";
    function setExpanded(expanded) {
      children.hidden = !expanded;
      toggle.setAttribute("aria-expanded", String(expanded));
      toggle.setAttribute("aria-label", `${expanded ? "收起" : "展开"}${option.label}`);
    }
    setExpanded(option.expanded);
    toggle.addEventListener("click", () => setExpanded(children.hidden));
    row.append(toggle);
    node.append(children);
  }
  return node;
}

function fillFilterMenu(field, options) {
  const state = menus.get(field);
  state.options = options;
  state.checkboxes = [];
  state.list.replaceChildren(...options.map((option) => renderFilterOption(field, option, state.checkboxes)));
  state.list.hidden = !options.length;
  state.empty.hidden = !!options.length;
  state.menu.open = false;
  syncFilterMenu(field);
}

function initializeFilterMenu(field) {
  const menu = $(field);
  const display = element("span", filterLabels[field], "filter-value");
  display.id = `${field}-value`;
  const summary = element("summary");
  summary.setAttribute("aria-labelledby", `${field}-label ${display.id}`);
  summary.append(display);
  const clear = element("button", "清空本项", "filter-clear");
  clear.type = "button";
  clear.addEventListener("click", () => {
    selections.get(field).clear();
    updateFilter(field);
  });
  const panel = element("div", "", "filter-panel");
  const actions = element("div", "", "filter-menu-actions");
  actions.append(clear);
  const list = element("ul", "", "filter-options");
  const empty = element("p", "暂无选项", "filter-empty");
  panel.append(actions, list, empty);
  menu.append(summary, panel);
  menus.set(field, { menu, summary, display, list, empty, options: [], checkboxes: [] });
}

function fillFilters() {
  const groupers = { "feature-type": featureTypeOptions, model: modelOptions };
  for (const field of filters) {
    const available = new Set(allRecords.flatMap((record) => filterValues(record, field)));
    if (field === "adaptation-priority" && reports.some((report) => report.hasPriorityAssessment)) {
      available.add("已评分");
    }
    const values = field === "closure" ? closureOrder : [...available].sort(nameOrder.compare);
    const matchesDefault = defaultFilterMatches[field];
    if (matchesDefault) {
      const selected = selections.get(field);
      for (const value of values.filter(matchesDefault)) selected.add(value);
    }
    const options = groupers[field]?.(values) ?? values.map((value) => filterOption(fieldLabel(field, value), value));
    fillFilterMenu(field, options);
  }
}

function renderRows(visible) {
  const tableBody = $("rows");
  const badgeFields = ["category", "grade", "performance-grade", "status"];
  if (!visible.length) {
    const row = element("tr");
    const cell = element("td", records.length ? "没有匹配的 PR，试试调整筛选条件。" : "当前范围暂无 PR。", "empty-table");
    cell.colSpan = 2 + badgeFields.length;
    row.append(cell);
    tableBody.replaceChildren(row);
    return;
  }
  tableBody.replaceChildren(...visible.map((record) => {
    const row = element("tr");
    const primary = element("td");
    const button = element("button", record.title, "pr-title");
    button.type = "button";
    button.addEventListener("click", () => showDetail(record));
    primary.append(button, element("div", `${record.repo} #${record.analysis.number} · ${record.archive}`, "pr-meta"));
    row.append(primary, element("td", record.summary || "—", "pr-summary"));
    for (const field of badgeFields) {
      const value = record[field];
      const cell = element("td");
      const badge = element("span", fieldLabel(field, value), "tag");
      if (value === UNRECORDED) badge.classList.add("unrecorded");
      if (value === "feature" || value === "已覆盖") badge.classList.add("tag-green");
      if (value === "performance") badge.classList.add("tag-blue");
      if (value === "待评估") badge.classList.add("tag-amber");
      cell.append(badge);
      row.append(cell);
    }
    return row;
  }));
}

function filteredRecords() {
  const query = $("search").value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
  const active = filters.map((field) => [field, selections.get(field)]).filter(([, selected]) => selected.size);
  $("clear").disabled = !selections.get("archive").size && !active.length && !$("search").value;
  return records.filter((item) => (
    active.every(([field, selected]) => filterValues(item, field).some((value) => selected.has(value)))
    && query.every((term) => item.searchTerms.includes(term))
  ));
}

function compareNumbers(a, b, ascending = false) {
  if (a === null || b === null) return Number(a === null) - Number(b === null);
  return ascending ? a - b : b - a;
}

function syncSortControls() {
  const ordersByKey = new Map();
  for (const { value } of sortControls) {
    const option = sortOptions[value];
    if (option && !ordersByKey.has(option.key)) ordersByKey.set(option.key, value);
  }
  const orders = [...ordersByKey.values()];
  const usedKeys = new Set();
  sortControls.forEach((control, index) => {
    control.disabled = index > orders.length;
    for (const option of control.options) {
      option.disabled = usedKeys.has(sortOptions[option.value]?.key);
    }
    control.value = orders[index] ?? "";
    if (control.value) usedKeys.add(sortOptions[control.value].key);
  });
}

function orderRecords(matches, orders) {
  const criteria = orders.filter(Boolean).map((order) => sortOptions[order]);
  return [...matches].sort((left, right) => {
    for (const { key, ascending } of criteria) {
      const comparison = compareNumbers(left[key], right[key], ascending);
      if (comparison) return comparison;
    }
    return compareNumbers(left.mergedAt, right.mergedAt);
  });
}

function renderTable(matches) {
  const start = (page - 1) * PAGE_SIZE;
  const end = Math.min(start + PAGE_SIZE, matches.length);
  const ordered = orderRecords(matches, sortControls.map((control) => control.value));
  renderRows(ordered.slice(start, end));
  $("result-count").textContent = `${number.format(matches.length)} 条结果 · 共 ${number.format(records.length)} 条`;
  $("page-range").textContent = matches.length ? `第 ${number.format(start + 1)}–${number.format(end)} 条` : "";
  $("previous").disabled = page === 1;
  $("next").disabled = end >= matches.length;
}

function applyFilters() {
  page = 1;
  const matches = filteredRecords();
  renderMetrics(matches);
  renderTable(matches);
  for (const field of ["category", "grade"]) {
    for (const bar of $(`${field}-chart`).querySelectorAll("button")) {
      bar.setAttribute("aria-pressed", String(selections.get(field).has(bar.dataset.value)));
    }
  }
}

function externalLink(label, url) {
  let parsed;
  try {
    parsed = new URL(url);
  } catch {
    return null;
  }
  if (parsed.protocol !== "https:" && parsed.protocol !== "http:") return null;
  const link = element("a", label || parsed.hostname);
  link.href = parsed.href;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  return link;
}

function appendEvidence(container, evidence, label) {
  const list = element("ul", "", "evidence");
  const urls = new Set();
  for (const source of array(evidence)) {
    const link = externalLink(label || source?.label, source?.url);
    if (!link || urls.has(link.href)) continue;
    urls.add(link.href);
    if (label && source?.label !== label) link.title = source?.label || "";
    const item = element("li");
    item.append(link);
    list.append(item);
  }
  if (!list.childElementCount) return false;
  if (label && list.childElementCount > 1) {
    Array.from(list.children).forEach((item, index) => {
      item.firstElementChild.textContent = `${label} ${index + 1}`;
    });
  }
  container.append(list);
  return true;
}

function appendSection(container, title, paragraphs, evidence, evidenceLabel) {
  const content = paragraphs.filter(Boolean);
  const section = element("section");
  section.append(element("h3", title));
  section.append(...content.map((text) => element("p", text)));
  const hasEvidence = appendEvidence(section, evidence, evidenceLabel);
  if (content.length || hasEvidence) container.append(section);
}

function displayTags(values, prefix) {
  const tags = textValues(values);
  return tags.length ? `${prefix} · ${tags.join("、")}` : "";
}

function applicableModels(row) {
  const models = textValues(row.applicable_models).join("、") || "未记录";
  const pairs = array(row.speculative_model_pairs)
    .filter((pair) => typeof pair?.target === "string" && pair.target && typeof pair.draft === "string" && pair.draft);
  if (pairs.length) {
    const combinations = pairs.map(({ target, draft }) => `原模型 ${target} / 草稿模型 ${draft}`).join(" ｜ ");
    const examples = models === "通用" && pairs.every(({ target }) => target !== "通用");
    return examples ? `通用（示例 · ${combinations}）` : combinations;
  }

  const speculative = textValues(row.feature_types).some((type) =>
    /^框架侧[：:]投机推理|^模型侧[：:]草稿模型与输出头\s*\/\s*(?:.*drafter|MTP head)/i.test(type));
  if (speculative) return `原模型 ${models} / 草稿模型 ${models === "通用" ? "随策略和配置而定" : "未记录"}`;
  return models;
}

function formatMetricComparison(metric, comparison) {
  const { baseline, current, unit, improvement_pct, source, scenario } = comparison;
  let improvement;
  let values = "";
  if (Number.isFinite(improvement_pct)) {
    improvement = improvement_pct / 100;
  } else {
    if (!Number.isFinite(baseline) || baseline <= 0 || !Number.isFinite(current) || current < 0 || !unit) return "";
    const direction = metric === "tps_per_device" ? 1 : -1;
    improvement = direction * (current - baseline) / baseline;
    values = `（${baseline} → ${current} ${unit}）`;
  }
  if (!Number.isFinite(improvement)) return "";
  return [`${improvementPercent.format(improvement)}${values}`, source, scenario].filter(Boolean).join(" · ");
}

function appendPerformance(container, performance, compact) {
  if (compact) {
    if (!performance) return;
    const {
      data = performance.summary,
      conclusion = performance.assessment,
      ascend = performance.ascend_assessment,
    } = performance.compact ?? {};
    appendSection(container, "性能评估", [
      `${performance.grade || "未记录"} · ${data || "原 PR 未提供可比的提升数据。"}`,
      [conclusion, ascend && `Ascend 侧 · ${ascend}`].filter(Boolean).join(" "),
    ], performance.evidence, "性能依据");
    return;
  }

  performance ??= {};
  const section = element("section");
  const grade = performance.grade || "未记录";
  section.append(element("h3", "性能评估"), element("h4", "性能收益等级"),
    element("p", performance.grade && performance.qualifier ? `${grade}（${performance.qualifier}）` : grade),
    element("h4", "具体提升数据"));

  const data = [];
  const evidence = [...array(performance.evidence)];
  for (const [metric, label] of Object.entries(performanceMetrics)) {
    const comparisons = performance.metrics?.[metric];
    if (typeof comparisons === "string" && comparisons.trim()) {
      data.push(`${label} · ${comparisons}`);
    }
    for (const comparison of array(comparisons).filter(Boolean)) {
      const result = formatMetricComparison(metric, comparison);
      if (result) data.push(`${label} · ${result}`);
      evidence.push(...array(comparison.evidence));
    }
  }
  for (const entry of array(performance.fallback).filter(Boolean)) {
    if (entry.result) data.push(`补充量化 · ${entry.result}`);
    evidence.push(...array(entry.evidence));
  }
  const summaryUsedAsData = !data.length && Boolean(performance.summary);
  if (!data.length) {
    data.push(performance.summary || (performance.assessment
      ? "归档未单独记录具体提升数据，原 PR 的分析见下方评估结论。"
      : "归档未提供具体提升数据。"));
  }
  section.append(...data.map((item) => element("p", item)), element("h4", "评估结论"));

  const upstream = [summaryUsedAsData ? "" : performance.summary, performance.assessment].filter(Boolean);
  section.append(element("p", `原 PR 提升 · ${upstream.shift() || (summaryUsedAsData ? "见具体提升数据。" : "归档未提供评估。")}`),
    ...upstream.map((item) => element("p", item)),
    element("p", `Ascend 侧预估 · ${performance.ascend_assessment || "归档未提供预估。"}`),
    element("h4", "证据链接"));
  if (!appendEvidence(section, evidence, "性能依据")) {
    section.append(element("p", "归档未提供可用的性能证据链接。"));
  }
  container.append(section);
}

function appendPrAnalysis(container, row) {
  const features = array(row.features).filter((item) => item?.name);
  const paragraphs = [];
  const evidence = [...array(row.evidence)];
  for (const feature of features) {
    paragraphs.push([feature.name, feature.assessment || feature.value].filter(Boolean).join(" · "));
    evidence.push(...array(feature.evidence));
  }
  if (!features.length) {
    paragraphs.push(row.performance?.assessment || (row.category === "performance" && row.reason));
    for (const implementation of array(row.operator_implementations)) {
      evidence.push(...array(implementation?.evidence));
    }
    evidence.push(...array(row.applicability_evidence));
  }
  appendSection(container, "PR 分析", paragraphs, evidence);
}

// Only format a small Markdown subset. Imported text never becomes HTML.
const publicRecordLink = /^https:\/\/github\.com\/(?:vllm-project\/(?:vllm-ascend|vllm)|sgl-project\/sglang)\/(?:pull\/[1-9]\d*(?:\/commits\/[a-f0-9]{40})?|issues\/[1-9]\d*|commit\/[a-f0-9]{7,40}|(?:blob|tree)\/[A-Za-z0-9_./+-]+)(?:#L[1-9]\d*(?:-L[1-9]\d*)?)?$/;

function appendRecordText(parent, text) {
  const tokens = /\[([^\[\]]{1,240})\]\((https:\/\/[^()\s]+)\)|(https:\/\/[^\s\x60()\[\]<>，。；、（）《》]+)|\*\*([^*]+)\*\*|\x60([^\x60]+)\x60/g;
  let start = 0;
  for (const match of text.matchAll(tokens)) {
    const [raw, label, link, plain, bold, code] = match;
    const url = link || plain;
    let node;
    if (url && publicRecordLink.test(url) && !/\/\.\.?\//.test(url)) {
      node = externalLink(label || url, url);
    } else if (bold) {
      node = element("strong", bold);
    } else if (code) {
      node = element("code", code);
    }
    parent.append(text.slice(start, match.index), node || raw);
    start = match.index + raw.length;
  }
  parent.append(text.slice(start));
}

function appendActualRecord(container, row) {
  const note = globalThis.analysisDashboardTracking?.[row.repo + "#" + row.number]?.actualRecord;
  if (typeof note?.markdown !== "string" || !note.markdown.trim()) return;
  const section = element("section", "", "actual-record");
  const heading = element("div", "", "actual-heading");
  heading.append(element("strong", "[实际适配记录]"));
  const updated = timestamp(note.updated_at);
  if (updated !== null) {
    const date = new Intl.DateTimeFormat("zh-CN", {
      timeZone: "Asia/Shanghai", dateStyle: "medium", timeStyle: "short",
    }).format(updated);
    const time = element("time", "更新于 " + date + "（北京时间）");
    time.dateTime = note.updated_at;
    heading.append(time);
  }
  section.append(heading);
  let list;
  for (const line of note.markdown.split(/\r?\n/)) {
    const text = line.trim();
    const item = /^(?:([-*+])|\d+[.)])\s+(?:\[([ xX])\]\s+)?(.+)$/.exec(text);
    if (item) {
      const tag = item[1] ? "ul" : "ol";
      if (list?.localName !== tag) {
        list = element(tag);
        section.append(list);
      }
      const entry = element("li");
      if (item[2]) {
        const box = element("input");
        box.type = "checkbox";
        box.checked = item[2] !== " ";
        box.disabled = true;
        box.setAttribute("aria-label", box.checked ? "已勾选" : "未勾选");
        entry.className = "record-check";
        entry.append(box);
      }
      appendRecordText(entry, item[3]);
      list.append(entry);
    } else {
      list = null;
      if (!text) continue;
      const title = /^(?:\*\*([^*]+)\*\*|#{4,6}\s+(.+))$/.exec(text);
      const block = element(title ? "h4" : "p");
      appendRecordText(block, title ? title[1] || title[2] : text);
      section.append(block);
    }
  }
  container.append(section);
}

function showDetail(record) {
  const row = record.analysis;
  $("detail-meta").textContent = `${record.repo} #${row.number} · ${record.archive}`;
  $("detail-title").textContent = record.title;
  const body = $("detail-body");
  body.replaceChildren();
  const link = externalLink("在 GitHub 查看 PR", record.url);
  if (link) body.append(link);
  appendSection(body, fieldLabel("category", record.category), [record.summary || "未记录"]);
  appendSection(body, "Ascend 适配", [row.adaptation?.grade, row.adaptation?.reason]);
  appendTrackingStatus(body, record);
  appendSection(body, "适用范围", [
    displayTags(row.applicable_platforms, "适用的平台") || "适用的平台 · 未记录",
    `适用的模型 · ${applicableModels(row)}`,
    displayTags(row.feature_types, "特性分类") || "特性分类 · 未记录",
  ]);
  appendPerformance(body, row.performance, record.compactPerformance);
  appendPrAnalysis(body, row);
  const adaptationRecord = element("details", "", "adaptation-record");
  adaptationRecord.append(element("summary", "适配记录"));
  const entries = textValues(row.adaptation_record);
  const steps = entries.filter((entry) => !entry.startsWith("[状态刷新] "));
  if (steps.length) {
    const list = element("ol");
    list.append(...steps.map((step) => element("li", step)));
    adaptationRecord.append(element("p", "[计划]"), list);
  }
  appendActualRecord(adaptationRecord, row);
  for (const entry of entries) {
    if (!entry.startsWith("[状态刷新] ")) continue;
    adaptationRecord.append(element("p", entry));
    const event = array(row.status_history).find((item) =>
      item?.review_snapshot && entry.startsWith(`[状态刷新] ${item.at} `));
    if (event) appendEvidence(adaptationRecord, event.evidence);
  }
  body.append(adaptationRecord);
  $("detail").showModal();
}

function appendTrackingStatus(container, record) {
  const closure = record.closure;
  if (closure === "未闭环" && record.status === UNRECORDED) return;
  const section = element("section");
  const heading = element("h3", "追踪状态");
  if (closure !== "未闭环") {
    const badge = element("span", closure, "tag closure-badge");
    badge.classList.add(closure === "已闭环" ? "tag-green" : "tag-blue");
    heading.append(" ", badge);
  }
  section.append(heading);
  if (record.status !== UNRECORDED) section.append(element("p", record.status));
  container.append(section);
}

function renderBaseline(reports) {
  const info = $("baseline-info");
  info.replaceChildren();
  $("baseline").open = false;
  for (const report of reports) {
    const baseline = report.baseline;
    if (baseline?.description) {
      appendSection(info, report.title || report.id, [baseline.description], baseline.evidence);
    }
  }
  $("baseline").hidden = !info.childElementCount;
}

function renderArchive() {
  const scope = selections.get("archive");
  const selected = scope.size ? reports.filter((report) => scope.has(report.id)) : reports;
  records = scope.size ? allRecords.filter((record) => scope.has(record.archive)) : allRecords;
  const description = selected.every((report) => report.daily) ? "日报" : "分析归档";
  $("archive-description").textContent = selected.length === 1
    ? selected[0].title || `${selected[0].id} · 上游合入与 Ascend 评估`
    : `汇总 ${number.format(selected.length)} 份${description}`;
  renderOverview();
  renderBaseline(selected);
  applyFilters();
  $("dashboard").hidden = false;
}

function showReports(imported) {
  reports = imported.sort((a, b) => nameOrder.compare(b.id, a.id));
  allRecords = reports.flatMap((report) => report.prs.map((row) => normalize(report, row)));
  const daily = reports.filter((report) => report.daily).map(({ id }) => filterOption(id, id));
  const other = reports.filter((report) => !report.daily).map(({ id, title }) => filterOption(title || id, id));
  const options = [];
  if (daily.length) options.push(filterGroup("全部日报", daily, true));
  options.push(...other);
  $("search").value = "";
  for (const selected of selections.values()) selected.clear();
  fillFilterMenu("archive", options);
  fillFilters();
  $("archive").hidden = false;
  renderArchive();
}

async function readJSON(file) {
  return JSON.parse((await file.text()).replace(/^\uFEFF/, ""));
}

async function readCaptureMetadata(file) {
  const titles = {};
  const mergeTimes = {};
  if (!file) return { titles, mergeTimes };
  try {
    const capture = await readJSON(file);
    for (const repository of array(capture?.repositories)) {
      for (const row of array(repository?.prs)) {
        const key = `${row?.repo}#${row?.number}`;
        if (typeof row?.title === "string") titles[key] = row.title;
        if (typeof row?.merged_at === "string") mergeTimes[key] = row.merged_at;
      }
    }
  } catch {
    // Capture metadata is optional.
  }
  return { titles, mergeTimes };
}

async function readReport(id, analysisFile, captureFile) {
  const analysis = await readJSON(analysisFile);
  const metadata = await readCaptureMetadata(captureFile);
  return prepareReport({ id, analysis, ...metadata });
}

function prepareReport({ id, analysis, titles = {}, mergeTimes = {} }) {
  if (!Array.isArray(analysis?.prs) || analysis.prs.some((row) => (
    typeof row?.repo !== "string" || !row.repo || !Number.isSafeInteger(row.number) || row.number < 1
  ))) {
    throw new Error("Invalid PR records");
  }
  const dateFromPath = /(?:^|\/)(\d{4}-\d{2}-\d{2})$/.exec(id)?.[1];
  const title = typeof analysis.report_title === "string" ? analysis.report_title : "";
  const archiveDate = dateFromPath ?? /(?:^|\s)(\d{4}-\d{2}-\d{2})$/.exec(title)?.[1];
  const archiveTime = archiveDate ? timestamp(`${archiveDate}T00:00:00+08:00`) : null;
  return {
    id,
    daily: Boolean(dateFromPath),
    title,
    baseline: analysis.baseline,
    compactPerformance: analysis.compact_performance === true,
    hasPriorityAssessment: Boolean(analysis.adaptation_priority_schema),
    priorityMin: analysis.adaptation_priority_schema?.version === 6 ? -7 : 0,
    priorityMax: analysis.adaptation_priority_schema?.max_score === 10 ? 10 : 100,
    prs: analysis.prs.map((row) => {
      const key = `${row.repo}#${row.number}`;
      const fallback = typeof row.title === "string" && row.title ? row.title : `${row.repo} #${row.number}`;
      const validRepo = /^[\w.-]+\/[\w.-]+$/.test(row.repo);
      return {
        analysis: row,
        title: titles[key] || fallback,
        mergedAt: timestamp(mergeTimes[key]) ?? timestamp(row.merged_at) ?? archiveTime,
        url: validRepo ? `https://github.com/${row.repo}/pull/${row.number}` : "",
      };
    }),
  };
}

function selectedAnalyses(files, fromDirectory) {
  if (!fromDirectory) return files.map((file) => ({ id: file.name, file }));
  const candidates = files.filter((file) => ["analysis.json", "capture.json"].includes(file.name));
  const captures = new Map(candidates.filter((file) => file.name === "capture.json").map((file) => [
    file.webkitRelativePath, file,
  ]));
  return candidates.filter((file) => file.name === "analysis.json").map((file) => {
    const relativePath = file.webkitRelativePath;
    const parts = relativePath.split("/");
    return {
      id: parts.slice(1, -1).join("/") || parts[0],
      file,
      capture: captures.get(relativePath.replace(/analysis\.json$/, "capture.json")),
    };
  });
}

async function importReports(files, fromDirectory) {
  const currentImport = ++importRequest;
  showNotice("正在读取本地分析数据…");
  const sources = selectedAnalyses(files, fromDirectory);
  const results = await Promise.allSettled(sources.map(({ id, file, capture }) => readReport(id, file, capture)));
  if (currentImport !== importRequest) return;

  const imported = results.filter((result) => result.status === "fulfilled").map((result) => result.value);
  const failed = sources.filter((_, index) => results[index].status === "rejected").map(({ id }) => id);
  if (!sources.length) {
    showNotice("所选文件夹内未找到 analysis.json，请选择项目中的 reports 文件夹。", true);
    return;
  }
  if (!imported.length) {
    showNotice(`无法读取 ${failed.join("、")}。请选择包含有效 PR 记录的 analysis.json。`, true);
    return;
  }

  showReports(imported);
  showNotice(failed.length ? `已读取 ${number.format(imported.length)} 份报告。${failed.join("、")} 读取失败。` : "", !!failed.length);
}

for (const [button, field, fromDirectory] of [
  ["open-file", "report-file", false],
  ["open-directory", "report-directory", true],
]) {
  const input = $(field);
  $(button).addEventListener("click", () => input.click());
  input.addEventListener("change", () => {
    const files = Array.from(input.files);
    input.value = "";
    if (files.length) importReports(files, fromDirectory);
  });
}
for (const field of fields) initializeFilterMenu(field);
document.addEventListener("click", (event) => {
  for (const { menu } of menus.values()) {
    if (menu.open && !menu.contains(event.target)) menu.open = false;
  }
});
document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape") return;
  for (const { menu, summary } of menus.values()) {
    if (menu.open && menu.contains(event.target)) {
      menu.open = false;
      summary.focus();
    }
  }
});
$("search").addEventListener("input", applyFilters);
sortControls.forEach((control, index) => {
  for (const [value, { label }] of Object.entries(sortOptions)) {
    control.add(new Option(label, value));
  }
  control.value = defaultSortOrder[index];
  control.addEventListener("change", () => {
    syncSortControls();
    page = 1;
    renderTable(filteredRecords());
  });
});
syncSortControls();
$("clear").addEventListener("click", () => {
  $("search").value = "";
  for (const field of fields) {
    selections.get(field).clear();
    syncFilterMenu(field);
  }
  renderArchive();
});
$("previous").addEventListener("click", () => {
  page -= 1;
  renderTable(filteredRecords());
});
$("next").addEventListener("click", () => {
  page += 1;
  renderTable(filteredRecords());
});

const bundledReports = array(globalThis.analysisDashboardReports);
const validReports = [];
const failedReports = [];
for (const report of bundledReports) {
  try {
    validReports.push(prepareReport(report));
  } catch {
    failedReports.push(report?.id || "未知报告");
  }
}
if (validReports.length) {
  showReports(validReports);
  showNotice(failedReports.length ? `以下随附报告读取失败，${failedReports.join("、")}。` : "", !!failedReports.length);
} else {
  showNotice("请选择项目中的 reports 文件夹以读取全部 analysis.json。");
}
