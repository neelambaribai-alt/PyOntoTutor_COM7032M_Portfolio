const LEARNER_ID = "student-session-1";

const state = {
  topics: [],
  dashboard: null,
  activeTopicId: null,
  topicItems: [],
  activeItemIndex: 0,
  selectedOption: null,
};

async function apiJson(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "API request failed");
  }
  return res.json();
}

function switchTab(tabName) {
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.tab === tabName);
  });
  document.querySelectorAll(".tab-panel").forEach((panel) => {
    panel.classList.toggle("active", panel.id === `tab-${tabName}`);
  });
  if (tabName === "analytics") {
    renderAnalytics();
  } else if (tabName === "ontology") {
    loadOntologyInspector();
  }
}

function renderSidebar() {
  const dash = state.dashboard;
  if (!dash) return;

  const pct = Math.round(dash.overall_mastery * 100);
  document.getElementById("overallMasteryPct").textContent = `${pct}%`;
  document.getElementById("overallMasteryBar").style.width = `${pct}%`;
  document.getElementById("solvedSummary").textContent =
    `${dash.solved_count} / ${dash.total_items} diagnostic tasks solved`;
  document.getElementById("learnerLevelPill").textContent =
    `Level: ${dash.learner_owl_class}`;
  document.getElementById("pathwayPill").textContent =
    `Pathway: ${dash.recommended_pathway}`;

  const rec = dash.recommended_next || {};
  document.getElementById("recTopicTitle").textContent = rec.title || "Complete!";
  document.getElementById("recReason").textContent = rec.reason || "";

  const listEl = document.getElementById("topicList");
  listEl.innerHTML = "";
  dash.topic_progress.forEach((tp) => {
    const li = document.createElement("li");
    li.className = `topic-item ${tp.topic_id === state.activeTopicId ? "active" : ""}`;
    const statusBadge = tp.mastered
      ? '<span class="badge badge-success">Mastered</span>'
      : tp.unlocked
      ? '<span class="badge">Ready</span>'
      : '<span class="badge badge-warn">Prereq Pending</span>';

    li.innerHTML = `
      <div class="topic-item-top">
        <span>${tp.title}</span>
      </div>
      <div class="topic-item-meta">
        <span>${tp.difficulty} &bull; ${tp.solved_items}/${tp.total_items} solved</span>
        ${statusBadge}
      </div>
    `;
    li.addEventListener("click", () => selectTopic(tp.topic_id));
    listEl.appendChild(li);
  });
}

async function selectTopic(topicId, itemIdx = 0) {
  state.activeTopicId = topicId;
  const data = await apiJson(`/api/topics/${encodeURIComponent(topicId)}/items`);
  const topic = data.topic;
  state.topicItems = data.items || [];
  state.activeItemIndex = Math.min(itemIdx, Math.max(0, state.topicItems.length - 1));
  state.selectedOption = null;

  document.getElementById("activeTopicClass").textContent = topic.owl_classes.join(" · ");
  document.getElementById("activeTopicDiff").textContent = topic.difficulty;
  document.getElementById("activeTopicTitle").textContent = topic.title;
  document.getElementById("activeTopicSummary").textContent = topic.concept_summary;

  const prereqEl = document.getElementById("prereqChips");
  prereqEl.innerHTML = topic.prerequisites.length
    ? topic.prerequisites
        .map((p) => `<span class="badge">Prereq: ${p.replace("Topic_", "")}</span>`)
        .join("")
    : '<span class="badge badge-success">Foundational Entry Topic</span>';

  const constructsEl = document.getElementById("constructTemplates");
  constructsEl.innerHTML = (topic.constructs || [])
    .map(
      (c) => `
      <div class="construct-card">
        <strong>${c.title}</strong>
        <pre>${escapeHtml(c.syntax_template)}</pre>
      </div>
    `
    )
    .join("");

  renderSidebar();
  renderCurrentItem();
  hideFeedback();
}

function renderCurrentItem() {
  const item = state.topicItems[state.activeItemIndex];
  if (!item) return;

  state.selectedOption = null;
  document.getElementById("btnSubmitAnswer").disabled = true;

  document.getElementById("itemClassBadge").textContent = item.owl_classes.join(" · ");
  document.getElementById("itemTitle").textContent = item.title;
  document.getElementById("itemCode").textContent = item.code_snippet;
  document.getElementById("itemPrompt").textContent = item.prompt;

  // Render dots
  const dotsEl = document.getElementById("itemDots");
  dotsEl.innerHTML = "";
  state.topicItems.forEach((it, idx) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `item-dot ${idx === state.activeItemIndex ? "active" : ""}`;
    btn.textContent = String(idx + 1);
    btn.addEventListener("click", () => {
      state.activeItemIndex = idx;
      renderCurrentItem();
      hideFeedback();
    });
    dotsEl.appendChild(btn);
  });

  // Render options
  const optsEl = document.getElementById("optionsContainer");
  optsEl.innerHTML = "";
  item.options.forEach((opt) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "option-btn";
    btn.innerHTML = `<span class="option-key">${opt.id}</span><span>${escapeHtml(opt.text)}</span>`;
    btn.addEventListener("click", () => {
      state.selectedOption = opt.id;
      optsEl.querySelectorAll(".option-btn").forEach((b) => b.classList.remove("selected"));
      btn.classList.add("selected");
      document.getElementById("btnSubmitAnswer").disabled = false;
    });
    optsEl.appendChild(btn);
  });
}

function hideFeedback() {
  const card = document.getElementById("feedbackCard");
  card.classList.add("hidden");
  card.classList.remove("correct", "incorrect");
}

function renderFeedback(result) {
  const card = document.getElementById("feedbackCard");
  card.classList.remove("hidden", "correct", "incorrect");
  card.classList.add(result.correct ? "correct" : "incorrect");

  const titleEl = document.getElementById("feedbackTitle");
  const badgeEl = document.getElementById("feedbackBadge");
  const msgEl = document.getElementById("feedbackMessage");
  const hintBox = document.getElementById("hintTiersBox");
  const hintList = document.getElementById("hintStepsList");
  const remBox = document.getElementById("remediationBox");
  const traceList = document.getElementById("reasoningTraceList");

  if (result.correct) {
    titleEl.textContent = "Correct Solution Verified!";
    badgeEl.textContent = `Solved in ${result.attempts} attempt(s)`;
    badgeEl.className = "badge badge-success";
    msgEl.textContent = result.explanation;
    hintBox.classList.add("hidden");
    remBox.classList.add("hidden");
  } else {
    const misc = result.misconception;
    titleEl.textContent = misc
      ? `Misconception Detected: ${misc.title}`
      : "Not Quite Right — Try Another Trace";
    badgeEl.textContent = misc ? `Hint Tier ${misc.current_tier} / 3` : "Hint";
    badgeEl.className = "badge badge-warn";
    msgEl.textContent = misc
      ? `${misc.description} (Pattern: ${misc.pattern})`
      : "Review the code step by step and try again.";

    if (misc && misc.all_hints && misc.all_hints.length) {
      hintBox.classList.remove("hidden");
      hintList.innerHTML = misc.all_hints
        .map((h, i) => `<li><strong>Tier ${i + 1}:</strong> ${escapeHtml(h)}</li>`)
        .join("");
    } else {
      hintBox.classList.add("hidden");
    }

    if (misc && misc.remediation_topics && misc.remediation_topics.length) {
      remBox.classList.remove("hidden");
      remBox.textContent =
        "Ontology Remediation Recommendation: Review " +
        misc.remediation_topics.map((r) => r.title).join(", ");
    } else {
      remBox.classList.add("hidden");
    }
  }

  traceList.innerHTML = (result.reasoning_trace || [])
    .map((line) => `<li>${escapeHtml(line)}</li>`)
    .join("");
}

async function handleSubmit() {
  const item = state.topicItems[state.activeItemIndex];
  if (!item || !state.selectedOption) return;

  const res = await apiJson("/api/submit", {
    method: "POST",
    body: JSON.stringify({
      learner_id: LEARNER_ID,
      item_id: item.id,
      selected_option: state.selectedOption,
    }),
  });
  state.dashboard = res.dashboard;
  renderSidebar();
  renderFeedback(res);
}

async function handleProgressiveHint() {
  const item = state.topicItems[state.activeItemIndex];
  if (!item) return;

  const res = await apiJson("/api/hint", {
    method: "POST",
    body: JSON.stringify({
      learner_id: LEARNER_ID,
      item_id: item.id,
    }),
  });
  if (res.diagnosis) {
    renderFeedback({
      correct: false,
      misconception: res.diagnosis,
      reasoning_trace: res.diagnosis.reasoning_trace,
    });
  }
}

function renderAnalytics() {
  const dash = state.dashboard;
  if (!dash) return;

  const grid = document.getElementById("analyticsTopicsGrid");
  grid.innerHTML = dash.topic_progress
    .map((tp) => {
      const pct = Math.round(tp.mastery_score * 100);
      return `
        <div class="metric-tile">
          <div class="small muted">${tp.difficulty}</div>
          <strong>${tp.title}</strong>
          <div class="val">${pct}%</div>
          <div class="progress-track"><div class="progress-fill" style="width:${pct}%"></div></div>
          <div class="small muted">${tp.solved_items} / ${tp.total_items} tasks &bull; Target ${Math.round(tp.mastery_threshold * 100)}%</div>
        </div>
      `;
    })
    .join("");

  const miscEl = document.getElementById("misconceptionAnalyticsList");
  if (!dash.misconceptions_observed.length) {
    miscEl.innerHTML = '<p class="muted">No misconceptions triggered in this session yet.</p>';
  } else {
    miscEl.innerHTML = dash.misconceptions_observed
      .map(
        (m) => `
        <div class="metric-tile" style="margin-bottom:0.6rem;">
          <strong>${m.title}</strong> <span class="badge badge-warn">${m.count}x observed</span>
          <div class="small muted">OWL Class: ${m.owl_classes.join(", ")}</div>
        </div>
      `
      )
      .join("");
  }
}

async function loadOntologyInspector() {
  const data = await apiJson("/api/ontology/summary");
  document.getElementById("ontoMetaText").textContent =
    `IRI: ${data.ontology_iri} | File: ${data.owl_file}`;

  document.getElementById("ontoMetricsGrid").innerHTML = `
    <div class="metric-tile"><div class="small muted">OWL Classes</div><div class="val">${data.classes_count}</div></div>
    <div class="metric-tile"><div class="small muted">Object Properties</div><div class="val">${data.object_properties_count}</div></div>
    <div class="metric-tile"><div class="small muted">Data Properties</div><div class="val">${data.data_properties_count}</div></div>
    <div class="metric-tile"><div class="small muted">Individuals</div><div class="val">${data.individuals_count}</div></div>
  `;

  document.getElementById("ontoClassesList").innerHTML = data.classes
    .map((c) => `<span class="badge">${c}</span>`)
    .join("");

  document.getElementById("ontoPropsList").innerHTML = [
    ...data.object_properties.map((p) => `<span class="badge badge-diff">obj:${p}</span>`),
    ...data.data_properties.map((p) => `<span class="badge badge-item">data:${p}</span>`),
  ].join("");

  document.getElementById("ontoMiscTableWrap").innerHTML = `
    <table>
      <thead>
        <tr><th>Misconception Individual</th><th>Title</th><th>OWL Class</th><th>Topic</th></tr>
      </thead>
      <tbody>
        ${data.misconceptions
          .map(
            (m) => `
          <tr>
            <td><code>${m.id}</code></td>
            <td>${escapeHtml(m.title)}</td>
            <td>${m.owl_classes.join(", ")}</td>
            <td>${m.topic_id.replace("Topic_", "")}</td>
          </tr>
        `
          )
          .join("")}
      </tbody>
    </table>
  `;
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

async function init() {
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  document.getElementById("btnSubmitAnswer").addEventListener("click", handleSubmit);
  document.getElementById("btnRequestHint").addEventListener("click", handleProgressiveHint);
  document.getElementById("btnNextQuestion").addEventListener("click", () => {
    if (!state.topicItems.length) return;
    state.activeItemIndex = (state.activeItemIndex + 1) % state.topicItems.length;
    renderCurrentItem();
    hideFeedback();
  });

  document.getElementById("btnJumpRecommended").addEventListener("click", () => {
    const recId = state.dashboard?.recommended_next?.topic_id;
    if (recId) selectTopic(recId);
  });

  document.getElementById("btnResetProgress").addEventListener("click", async () => {
    state.dashboard = await apiJson(`/api/reset/${encodeURIComponent(LEARNER_ID)}`, {
      method: "POST",
    });
    renderSidebar();
    hideFeedback();
    selectTopic(state.dashboard.topic_progress[0].topic_id, 0);
  });

  const [topicsData, dashData] = await Promise.all([
    apiJson("/api/topics"),
    apiJson(`/api/dashboard/${encodeURIComponent(LEARNER_ID)}`),
  ]);
  state.topics = topicsData.topics;
  state.dashboard = dashData;
  const firstTopic = dashData.recommended_next?.topic_id || state.topics[0]?.id;
  if (firstTopic) {
    await selectTopic(firstTopic, 0);
  }
}

init().catch((err) => {
  console.error(err);
});
