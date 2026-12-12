import {
  methods,
  methodNames,
  stateOf,
  filtered,
  reviewPacket,
  parseCsv,
  caseTitle,
} from "./engine.mjs";
const $ = (id) => document.getElementById(id);
let evidence,
  selected,
  method = "boundary",
  visibleLimit = 30,
  timer = null,
  stage = 0,
  undo = null;
const localSources = new Map();
const titles = {
  witness: "Witness found",
  unresolved: "Unresolved",
  outside_prepared_scope: "Outside scope",
};
const steps = [
  "Start with the saved database rows below. These satisfy this page’s authored contract, not a verified original schema.",
  "Run both query translations on the same rows. SQLite and DuckDB must agree on each normalized output.",
  "Compare output bags and arity. A difference is a witness under this contract; absence of a witness remains unresolved.",
];
function element(tag, text, className) {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (className) e.className = className;
  return e;
}
function localRead(key) {
  try {
    return localStorage.getItem(key) || "";
  } catch {
    return "";
  }
}
function noteKey() {
  return "rewrite-witness-note:" + selected.id;
}
function saveNotes() {
  try {
    localStorage.setItem(noteKey(), $("notes").value);
    $("note-status").textContent = "Saved on this browser.";
  } catch {
    $("note-status").textContent =
      "Browser storage is unavailable. Export your review to keep these notes.";
  }
}
function stop() {
  if (timer) clearInterval(timer);
  timer = null;
  $("play").textContent = "Play explanation";
}
function drawStage() {
  document
    .querySelectorAll(".flow-stage")
    .forEach((e, i) => e.classList.toggle("active", i <= stage));
  document
    .querySelectorAll(".mobile-flow li")
    .forEach((e) =>
      e.classList.toggle("active", Number(e.dataset.stage) <= stage),
    );
  $("step-text").textContent = steps[stage];
  $("step").disabled = stage === 2;
}
function table(headers, rows, caption) {
  const wrap = element("div", undefined, "table-wrap"),
    t = element("table");
  t.append(element("caption", caption));
  const head = element("thead"),
    tr = element("tr");
  headers.forEach((h) => {
    const th = element("th", h);
    th.scope = "col";
    tr.append(th);
  });
  head.append(tr);
  t.append(head);
  const body = element("tbody");
  if (!rows.length) {
    const row = element("tr"),
      cell = element("td", "No rows");
    cell.colSpan = Math.max(1, headers.length);
    row.append(cell);
    body.append(row);
  }
  for (const values of rows) {
    const row = element("tr");
    for (const value of values)
      row.append(element("td", value === null ? "NULL" : String(value)));
    body.append(row);
  }
  t.append(body);
  wrap.append(t);
  return wrap;
}
function outputRows(output) {
  return output.bag.map((row) =>
    row.map(([type, value]) => (type === "null" ? "NULL" : value)),
  );
}
function renderList() {
  const rows = filtered(evidence.cases, {
    query: $("search").value,
    collection: $("collection").value,
    state: $("state").value,
    method,
  });
  $("case-count").textContent =
    `${rows.length} matching cases · showing ${Math.min(visibleLimit, rows.length)}`;
  $("case-list").replaceChildren();
  for (const item of rows.slice(0, visibleLimit)) {
    const button = element("button", item.id);
    button.type = "button";
    button.setAttribute("aria-current", String(item.id === selected.id));
    button.append(element("small", caseTitle(item)));
    button.append(element("small", titles[stateOf(item, method)]));
    button.addEventListener("click", () => {
      saveNotes();
      selectCase(item);
    });
    $("case-list").append(button);
  }
  if (!rows.length)
    $("case-list").append(
      element(
        "p",
        "No matching cases. Try clearing the search or changing a filter.",
      ),
    );
  $("more").hidden = rows.length <= visibleLimit;
}
function selectCase(item) {
  selected = item;
  stop();
  stage = 0;
  drawStage();
  undo = null;
  $("undo-notes").disabled = true;
  $("case-id").textContent = item.id;
  $("case-title").textContent = caseTitle(item);
  const state = stateOf(item, method),
    result = item.result.methods?.[method];
  $("badge").className = "badge " + state;
  $("badge").textContent = titles[state];
  document
    .querySelectorAll("[data-method]")
    .forEach((button) =>
      button.setAttribute(
        "aria-pressed",
        String(button.dataset.method === method),
      ),
    );
  $("case-summary").textContent =
    state === "outside_prepared_scope"
      ? `This pair was not prepared for engine search: ${item.result.reason}. It remains in the full 650-pair accounting.`
      : state === "witness"
        ? `Both engines agreed on a difference at instance ${result.attempts} of at most 24. Inspect the rows and normalized outputs below.`
        : `No accepted witness in ${result.attempts} instances. This does not establish equivalence; errors and disagreements are counted separately.`;
  $("query-pair").replaceChildren();
  const availableSql =
    item.authored_sql ||
    localSources.get(item.source_file_sha256)?.[item.source_row - 1];
  if (availableSql) {
    const grid = element("div", undefined, "query-grid");
    availableSql.forEach((query, i) => {
      const box = element("div");
      box.append(
        element(
          "h4",
          (item.authored_sql ? "Authored query " : "Locally loaded query ") +
            (i ? "B" : "A"),
        ),
        element("pre", query),
      );
      grid.append(box);
    });
    $("query-pair").append(grid);
  } else
    $("query-pair").append(
      element(
        "p",
        "Released query text is not bundled. Use the source file, row and hash in the contract panel to retrieve it from the pinned upstream release.",
        "small",
      ),
    );
  const witness = $("witness");
  witness.replaceChildren();
  if (result?.counts)
    witness.append(
      element(
        "p",
        Object.entries(result.counts)
          .map(([k, v]) => `${k.replaceAll("_", " ")}: ${v}`)
          .join(" · "),
        "counts",
      ),
    );
  if (state === "witness") {
    witness.append(element("h4", "Saved database instance"));
    for (const [name, rows] of Object.entries(result.database)) {
      const block = element("div", undefined, "data-block");
      block.append(
        table(
          item.contract.columns.map((c) => c.name),
          rows,
          `${name} · ${rows.length} row${rows.length === 1 ? "" : "s"}`,
        ),
      );
      witness.append(block);
    }
    const outputs = element("div", undefined, "tables");
    result.outputs.forEach((out, i) =>
      outputs.append(
        table(
          Array.from({ length: out.arity }, (_, j) => "Column " + (j + 1)),
          outputRows(out),
          `Query ${i ? "B" : "A"} · ${out.bag.length} rows · arity ${out.arity}`,
        ),
      ),
    );
    witness.append(element("h4", "Normalized outputs"), outputs);
  } else
    witness.append(
      element(
        "p",
        state === "unresolved"
          ? "There is no accepted saved instance to replay for this method. Try another method or choose a witnessed case."
          : "This query pair is outside the implemented parser or semantics scope. No engine result is claimed.",
        "notice",
      ),
    );
  $("contract-body").replaceChildren();
  if (item.contract) {
    $("contract-body").append(
      element("p", item.contract.schema_assumption),
      element("p", item.contract.result_semantics),
      element(
        "p",
        "Numeric comparison: round to eight decimal places, then 12 significant digits.",
      ),
      element("p", item.contract.translation),
    );
    $("contract-body").append(
      table(
        ["Runtime table", "Source table"],
        item.contract.tables.map((t) => [t.name, t.source_name]),
        "Namespace mapping",
      ),
    );
    $("contract-body").append(
      table(
        ["Column", "Authored type"],
        item.contract.columns.map((c) => [c.name, c.type]),
        "Columns on every physical table",
      ),
    );
  }
  for (const key of [
    "source_file",
    "source_row",
    "source_file_sha256",
    "pair_sha256",
    "contract_sha256",
  ])
    if (item[key])
      $("contract-body").append(element("p", `${key}: ${item[key]}`));
  $("contract-body").append(
    element("p", "Source commit: " + evidence.source.commit),
  );
  $("notes").value = localRead(noteKey());
  $("note-status").textContent = "";
  $("export").disabled = false;
  renderList();
}
function populateCoverage() {
  const s = evidence.summary;
  $("coverage").replaceChildren(
    table(
      ["Method", "Witness pairs", "Prepared pairs", "Full source pairs"],
      methods.map((m) => [methodNames[m], s.witness_counts[m], 276, 650]),
      "Accepted witnesses under authored contracts",
    ),
  );
  $("coverage").append(
    element(
      "p",
      "374 of 650 source pairs were outside the prepared scope. Among 276 prepared pairs, execution errors and engine disagreements occurred; these are neither equivalent nor non-equivalent decisions.",
    ),
  );
  $("coverage").append(
    table(
      ["Method", "Execution-error instances", "Engine-disagreement instances"],
      methods.map((m) => [
        methodNames[m],
        s.instance_outcomes[m].execution_error || 0,
        s.instance_outcomes[m].engine_disagreement || 0,
      ]),
      "Failures by attempted instance, not unique pair",
    ),
  );
}
async function load() {
  $("load-state").hidden = false;
  $("load-state").textContent = "Loading saved examples…";
  $("retry").hidden = true;
  try {
    const response = await fetch("evidence.json", { cache: "no-store" });
    if (!response.ok) throw new Error("HTTP " + response.status);
    evidence = await response.json();
    if (evidence.cases.length !== 660)
      throw new Error("Unexpected evidence size");
    populateCoverage();
    $("workspace").hidden = false;
    $("load-state").hidden = true;
    selectCase(evidence.cases.find((c) => c.id === "control:duplicate_change"));
  } catch (error) {
    $("load-state").textContent =
      "Saved examples could not be loaded. Check your connection and retry.";
    $("retry").hidden = false;
  }
}
$("retry").addEventListener("click", load);
for (const id of ["search", "collection", "state"])
  $(id).addEventListener(id === "search" ? "input" : "change", () => {
    visibleLimit = 30;
    renderList();
  });
$("more").addEventListener("click", () => {
  visibleLimit += 30;
  renderList();
});
document.querySelectorAll("[data-method]").forEach((button) =>
  button.addEventListener("click", () => {
    saveNotes();
    method = button.dataset.method;
    selectCase(selected);
  }),
);
$("save-notes").addEventListener("click", saveNotes);
$("clear-notes").addEventListener("click", () => {
  undo = $("notes").value;
  $("notes").value = "";
  saveNotes();
  $("undo-notes").disabled = false;
});
$("undo-notes").addEventListener("click", () => {
  if (undo !== null) {
    $("notes").value = undo;
    saveNotes();
    undo = null;
    $("undo-notes").disabled = true;
  }
});
$("export").addEventListener("click", () => {
  saveNotes();
  const packet = reviewPacket(
    selected,
    method,
    $("notes").value,
    evidence.scope,
  );
  const blob = new Blob([JSON.stringify(packet, null, 2) + "\n"], {
    type: "application/json",
  });
  const url = URL.createObjectURL(blob),
    link = element("a");
  link.href = url;
  link.download = `rewrite-witness-${selected.id.replace(":", "-")}-${method}.json`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 10000);
});
$("step").addEventListener("click", () => {
  stop();
  stage = Math.min(2, stage + 1);
  drawStage();
});
$("play").addEventListener("click", () => {
  if (timer) {
    stop();
    return;
  }
  stage = 0;
  drawStage();
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
    $("step-text").textContent =
      "Reduced motion is enabled. Use Next step for the static explanation.";
    return;
  }
  $("play").textContent = "Pause explanation";
  timer = setInterval(() => {
    stage++;
    drawStage();
    if (stage === 2) stop();
  }, 1800);
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
new IntersectionObserver((entries) => {
  if (!entries[0].isIntersecting) stop();
}).observe(document.querySelector(".sequence"));
const dialog = $("ui-editor-modal");
$("edit-notes").addEventListener("click", () => {
  $("editor-text").value = $("notes").value;
  dialog.showModal();
});
$("apply-edit").addEventListener("click", () => {
  $("notes").value = $("editor-text").value;
  saveNotes();
});
let large = false;
$("font-size").addEventListener("click", () => {
  large = !large;
  document.documentElement.style.setProperty(
    "--font-scale",
    large ? "1.2" : "1",
  );
  $("font-size").textContent = large ? "A−" : "A+";
  $("font-size").setAttribute(
    "aria-label",
    large ? "Reset text size" : "Increase text size",
  );
});
load();

$("source-csv").addEventListener("change", async () => {
  const file = $("source-csv").files[0];
  if (!file) return;
  if (file.size > 8000000) {
    $("source-status").textContent = "File exceeds the 8 MB local limit.";
    return;
  }
  try {
    const bytes = await file.arrayBuffer();
    const hash = Array.from(
      new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)),
      (b) => b.toString(16).padStart(2, "0"),
    ).join("");
    const source = evidence.cases.find((c) => c.source_file_sha256 === hash);
    if (!source) throw new Error("Source hash does not match any pinned file.");
    const rows = parseCsv(new TextDecoder().decode(bytes));
    const headers = rows.shift();
    const a = headers.indexOf("SQL_Statement"),
      b = headers.indexOf("Equivalent_Queries");
    if (a < 0 || b < 0) throw new Error("Required columns are missing.");
    localSources.set(
      hash,
      rows.map((row) => [row[a], row[b]]),
    );
    selectCase(selected);
    $("source-status").textContent =
      `Loaded ${rows.length} rows from ${source.source_file}. Verified SHA-256. Nothing uploaded.`;
  } catch (error) {
    $("source-status").textContent = error.message;
  }
});
