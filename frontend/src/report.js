export function reportPayload(result, notebookName, submissionName, decisions = {}) {
  return {
    report_version: "1.0",
    generated_at: new Date().toISOString(),
    profile_id: result.profile_id,
    profile_version: result.profile_version,
    profile_name: result.profile_name,
    profile_source_note: result.profile_source_note,
    notebook_name: notebookName,
    submission_name: submissionName || null,
    notebook_executed: false,
    customer_validation_evidence: false,
    ai_status: result.ai_status || "not_requested",
    findings: result.findings.map((finding) => ({
      ...finding,
      coach_decision: decisions[finding.id]?.decision || finding.coach_decision || "unresolved",
      coach_note: decisions[finding.id]?.note || finding.coach_note || "",
    })),
    limitations: [
      "This profile and all included examples are synthetic, not official competition requirements.",
      "The notebook was parsed as data only and was not executed.",
      "No issue found by a check does not prove safety, compliance, successful execution, or absence of leakage.",
    ],
  };
}

export function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  })[char]);
}

const statusLabel = {
  issue_found: "Issue found",
  no_issue_found: "No issue found by this check",
  not_checked: "Not checked",
  needs_coach_review: "Needs coach review",
};

export function reportHtml(report) {
  const cards = report.findings.map((finding) => `
    <article class="finding">
      <div class="finding-top"><h2>${escapeHtml(finding.check_name)}</h2><span>${escapeHtml(statusLabel[finding.status] || finding.status)}</span></div>
      <p><b>Severity:</b> ${escapeHtml(finding.severity)} · <b>Evidence:</b> ${escapeHtml(finding.evidence_location)}</p>
      <pre>${escapeHtml(finding.evidence)}</pre>
      <p><b>Requirement:</b> ${escapeHtml(finding.requirement_id || "None supplied")}</p>
      <p><b>Next step:</b> ${escapeHtml(finding.suggested_next_step)}</p>
      <p><b>Coach decision:</b> ${escapeHtml(finding.coach_decision)} ${escapeHtml(finding.coach_note)}</p>
      <p><b>Limitation:</b> ${escapeHtml(finding.limitation)}</p>
      ${finding.ai_explanation ? `<p><b>AI suggestion (not a verdict):</b> ${escapeHtml(finding.ai_explanation)}<br><b>Cites:</b> ${escapeHtml((finding.ai_citations || []).join(", "))}</p>` : ""}
    </article>`).join("");
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Notebook Preflight review</title><style>
    body{font:15px/1.55 system-ui,sans-serif;color:#172137;max-width:900px;margin:40px auto;padding:0 24px}h1{font-size:30px;margin-bottom:4px}.meta{color:#56637a}.notice{background:#fff5dc;padding:14px 16px;border-radius:12px;border:1px solid #f0dfb7}.finding{border:1px solid #dce3ec;border-radius:14px;padding:18px;margin:16px 0;break-inside:avoid}.finding-top{display:flex;justify-content:space-between;gap:16px}.finding h2{margin:0;font-size:18px}pre{white-space:pre-wrap;background:#f3f6fa;padding:12px;border-radius:8px}@media print{body{margin:0;max-width:none}.finding{border-color:#bbb}}
    </style></head><body><h1>Notebook Preflight review</h1><p class="meta">${escapeHtml(report.profile_name)} · ${escapeHtml(report.profile_id)} v${escapeHtml(report.profile_version)} · ${escapeHtml(report.generated_at)}</p><p>${escapeHtml(report.profile_source_note || "Synthetic profile")}</p><div class="notice"><b>Not an official competition verdict.</b> This profile is synthetic. Notebook executed: no. This report does not prove safety, rule compliance, successful execution, or absence of leakage.</div><p><b>Notebook:</b> ${escapeHtml(report.notebook_name)}<br><b>Submission:</b> ${escapeHtml(report.submission_name || "Not supplied")}</p>${cards}<h2>Limitations</h2><ul>${report.limitations.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul></body></html>`;
}

export function downloadFile(name, content, type) {
  const blob = new Blob([content], { type });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = name;
  document.body.append(anchor);
  anchor.click();
  anchor.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}
