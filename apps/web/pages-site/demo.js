// A browser-only illustration using fixed synthetic Harbor text. No network calls.
const samples = {
  dr: {
    source: "Harbor addendum 1 · DR-01",
    excerpt: "[DR-01] The platform must provide disaster recovery. rto=4 hours\nRPO and recovery location remain unconfirmed.",
    title: "Which RPO and recovery location should the bid assume?",
    detail: "The addendum answers RTO but leaves RPO and location unresolved. An architect must confirm both before scope is committed.",
    question: "Confirm the required recovery point objective and recovery location for bid workloads.",
    type: "OPEN DECISION",
  },
  net: {
    source: "Harbor annexure B · NET-01",
    excerpt: "[NET-01] bandwidth=1 Gbps; resilience=dual circuit\nThe client has specified both connectivity inputs; do not ask for them again.",
    title: "Connectivity inputs are answered.",
    detail: "The annexure supplies bandwidth and circuit resilience. This preview closes those two questions instead of issuing a duplicate clarification.",
    type: "ANSWERED IN SOURCE",
  },
  ai: {
    source: "Harbor RFP · AI-01",
    excerpt: "[AI-01] Provide an internal AI assistant over approved business documents.",
    title: "Which documents and access rules are in scope?",
    detail: "The source names an assistant but does not identify the approved corpus, permission boundaries or content owner.",
    question: "Confirm the approved document corpus, access rules and content owner for the internal assistant.",
    type: "OPEN DECISION",
  },
};

const buttons = [...document.querySelectorAll("[data-finding]")];
const approve = document.querySelector("#approve");
const issue = document.querySelector("#issue");
const answer = document.querySelector("#answer");
const download = document.querySelector("#download");
const reset = document.querySelector("#reset");
const status = document.querySelector("#sample-status");
const approved = new Map();
let selected = "dr";
let revision = 1;
let issuedCsv = null;
let answerApplied = false;

function render() {
  const item = samples[selected];
  document.querySelector("#source-name").textContent = item.source;
  document.querySelector("#source-text").textContent = item.excerpt;
  document.querySelector("#finding-title").textContent = item.title;
  document.querySelector("#finding-detail").textContent = item.detail;
  document.querySelector("#finding-type").textContent = item.type;
  document.querySelector("#revision").textContent = `REVIEW REVISION ${revision}`;
  for (const button of buttons) {
    const active = button.dataset.finding === selected;
    button.classList.toggle("active", active);
    button.setAttribute("aria-pressed", String(active));
  }
  for (const id of ["dr", "ai"]) {
    const state = document.querySelector(`[data-state="${id}"]`);
    const current = approved.get(id) === revision;
    state.textContent = current ? "Approved for this revision" : id === "dr" && answerApplied ? "Stale after answer" : "Needs review";
    state.className = `finding-state ${current ? "approved" : id === "dr" && answerApplied ? "stale" : ""}`;
  }
  approve.hidden = selected === "net";
  approve.disabled = selected === "net" || approved.get(selected) === revision;
  approve.textContent = approved.get(selected) === revision ? "Approved for this revision" : "Approve this question";
  issue.disabled = !!issuedCsv || approved.get("dr") !== revision || approved.get("ai") !== revision;
  answer.disabled = !issuedCsv || answerApplied;
  download.hidden = !issuedCsv;
}

function csvCell(value) {
  return `"${value.replaceAll('"', '""')}"`;
}

function downloadSnapshot() {
  if (!issuedCsv) return;
  const url = URL.createObjectURL(new Blob([issuedCsv], { type: "text/csv;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = "BidClarity_Harbor_Synthetic_Preview.csv";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

buttons.forEach((button) => button.addEventListener("click", () => {
  selected = button.dataset.finding;
  render();
}));
approve.addEventListener("click", () => {
  approved.set(selected, revision);
  status.textContent = approved.get("dr") === revision && approved.get("ai") === revision
    ? "Both open questions are approved. Issue the sample register."
    : "Question approved. Review the other open finding.";
  render();
});
issue.addEventListener("click", () => {
  if (issue.disabled) return;
  issuedCsv = ["Source,Question,Status", ...["dr", "ai"].map((id) =>
    [samples[id].source, samples[id].question, "Approved at revision 1"].map(csvCell).join(","),
  )].join("\r\n");
  status.textContent = "Sample register issued. Its downloaded snapshot stays unchanged after an answer.";
  render();
  downloadSnapshot();
});
answer.addEventListener("click", () => {
  if (answer.disabled) return;
  answerApplied = true;
  revision += 1;
  approved.clear();
  selected = "dr";
  samples.dr = {
    ...samples.dr,
    source: "Harbor sample response · DR-01",
    excerpt: "[DR-01] The client confirms an RPO of 30 minutes. Recovery location remains to be agreed.",
    title: "RPO answered; recovery location still open.",
    detail: "The sample response closes only RPO. The prior approval is stale at revision 2; recovery location needs a fresh decision. The issued CSV remains as it was.",
    question: "Confirm the recovery location for bid workloads.",
  };
  status.textContent = "Sample answer applied. Prior approvals are stale; the issued CSV remains available.";
  render();
});
download.addEventListener("click", downloadSnapshot);
reset.addEventListener("click", () => location.reload());
render();
