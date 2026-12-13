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
  const cards = report.findings.map((finding) => {
    const statusClass = {
      issue_found: "issue",
      no_issue_found: "clear",
      not_checked: "unchecked",
      needs_coach_review: "review",
    }[finding.status] || "unchecked";
    return `
      <article class="finding ${statusClass}">
        <div class="finding-head">
          <div><p class="kicker">${escapeHtml(finding.category || "check")} · ${escapeHtml(finding.severity)}</p><h2>${escapeHtml(finding.check_name)}</h2></div>
          <span class="status">${escapeHtml(statusLabel[finding.status] || finding.status)}</span>
        </div>
        <p class="evidence">${escapeHtml(finding.evidence)}</p>
        <dl class="detail-grid">
          <div><dt>Evidence location</dt><dd><code>${escapeHtml(finding.evidence_location)}</code></dd></div>
          <div><dt>Requirement</dt><dd><code>${escapeHtml(finding.requirement_id || "None supplied")}</code></dd></div>
          <div><dt>Coach decision</dt><dd>${escapeHtml(finding.coach_decision || "unresolved")}</dd></div>
          ${finding.coach_note ? `<div class="note"><dt>Coach note</dt><dd>${escapeHtml(finding.coach_note)}</dd></div>` : ""}
        </dl>
        <p class="next-step"><b>Suggested next step</b>${escapeHtml(finding.suggested_next_step)}</p>
        ${finding.ai_explanation ? `<div class="ai-note"><b>AI suggestion · not a verdict</b><p>${escapeHtml(finding.ai_explanation)}</p><small>Cites: ${escapeHtml((finding.ai_citations || []).join(", "))}</small></div>` : ""}
        <p class="limitation"><b>Limit</b>${escapeHtml(finding.limitation)}</p>
      </article>`;
  }).join("");

  return `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Notebook Preflight · Review report</title>
  <style>
    :root{color-scheme:light;--paper:#f6f5f0;--surface:#fffefa;--ink:#202a31;--soft:#516069;--muted:#77817e;--line:#dedfd6;--teal:#176a61;--teal-pale:#e6f1ed;--ochre:#805b24;--ochre-pale:#f5ecdc;--red:#a74434;--red-pale:#f8e9e4;font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font-size:14px;line-height:1.55}.page{width:min(920px,calc(100% - 40px));margin:40px auto 64px}.masthead{display:flex;justify-content:space-between;align-items:center;padding-bottom:18px;border-bottom:1px solid var(--line)}.brand{display:flex;align-items:center;gap:10px;font-family:Georgia,"Times New Roman",serif;font-size:17px}.mark{display:grid;place-items:center;width:34px;height:34px;border:1px solid #bdc9bf;border-radius:50%;color:var(--teal);background:var(--teal-pale);font-size:12px;font-weight:700}.mast-meta{color:var(--muted);font-size:10px}.intro{padding:35px 0 23px}.eyebrow,.kicker{margin:0 0 7px;color:var(--teal);font-size:9px;font-weight:800;letter-spacing:.13em;text-transform:uppercase}.intro h1{margin:0;font:500 clamp(34px,6vw,48px)/1 Georgia,"Times New Roman",serif;letter-spacing:-.045em}.meta{margin:12px 0 0;color:var(--soft);font-size:11px}.notice{display:flex;gap:11px;margin:0 0 24px;padding:14px 16px;border:1px solid #e4d6bb;border-radius:7px;color:#655334;background:#f8f1e4;font-size:11px}.notice b{color:#4e3f24}.notice-icon{display:grid;flex:0 0 20px;place-items:center;width:20px;height:20px;border:1px solid #c6a66e;border-radius:50%;font-weight:800}.file-meta{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:23px}.file-meta div{padding:12px;border:1px solid var(--line);border-radius:6px;background:var(--surface)}.file-meta dt,.detail-grid dt{color:var(--muted);font-size:9px;font-weight:750;letter-spacing:.05em;text-transform:uppercase}.file-meta dd,.detail-grid dd{margin:4px 0 0;color:var(--soft);font-size:11px;overflow-wrap:anywhere}.finding{margin:12px 0;padding:19px 20px;border:1px solid var(--line);border-left:3px solid var(--line);border-radius:7px;background:var(--surface);break-inside:avoid}.finding.issue{border-left-color:var(--red)}.finding.review{border-left-color:#b58239}.finding.clear{border-left-color:var(--teal)}.finding-head{display:flex;align-items:flex-start;justify-content:space-between;gap:15px}.finding-head h2{margin:0;font:600 19px/1.2 Georgia,"Times New Roman",serif}.kicker{margin-bottom:4px;color:var(--muted);font-size:8px}.status{flex:0 0 auto;padding:5px 8px;border-radius:4px;color:var(--soft);background:#eff0ec;font-size:9px;font-weight:750}.review .status{color:var(--ochre);background:var(--ochre-pale)}.issue .status{color:var(--red);background:var(--red-pale)}.clear .status{color:var(--teal);background:var(--teal-pale)}.evidence{margin:15px 0;padding:11px 12px;border-radius:5px;color:var(--ink);background:#f2f3ee;font-size:11px;overflow-wrap:anywhere}.detail-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px 18px;margin:0}.detail-grid>div{min-width:0}.detail-grid .note{grid-column:1/-1}.detail-grid code{font-size:9px;overflow-wrap:anywhere}.next-step,.limitation{margin:12px 0 0;color:var(--soft);font-size:10px;line-height:1.55}.next-step b,.limitation b{display:block;margin-bottom:2px;color:var(--ink);font-size:9px;text-transform:uppercase;letter-spacing:.04em}.limitation{padding-top:10px;border-top:1px solid #ecece5;color:var(--muted)}.ai-note{margin-top:12px;padding:11px;border:1px solid #e5dcc6;border-radius:5px;color:#624f2d;background:#faf5e9;font-size:10px}.ai-note p{margin:4px 0}.ai-note small{color:var(--muted)}.limits{margin-top:25px;padding:18px;border:1px solid var(--line);border-radius:7px;background:var(--surface)}.limits h2{margin:0 0 8px;font:600 19px Georgia,"Times New Roman",serif}.limits ul{margin:0;padding-left:18px;color:var(--soft);font-size:10px}.footer{display:flex;justify-content:space-between;gap:14px;margin-top:24px;padding-top:13px;border-top:1px solid var(--line);color:var(--muted);font-size:9px}@media(max-width:600px){.page{width:calc(100% - 24px);margin:20px auto 36px}.intro{padding:26px 0 18px}.file-meta{grid-template-columns:1fr}.finding{padding:15px 13px}.finding-head{display:grid}.status{justify-self:start}.detail-grid{grid-template-columns:1fr}.detail-grid .note{grid-column:auto}.footer{display:grid}}@media print{body{background:#fff;font-size:11px}.page{width:auto;margin:0;padding:0}.masthead,.intro,.file-meta,.finding,.limits{break-inside:avoid}.finding{box-shadow:none;border-color:#c9cec9}.notice{background:#fff8e9}.footer{margin-top:16px}}
    :root{--paper:#e8e0c0;--surface:#f1e9cd;--ink:#17131e;--soft:#514a52;--muted:#625b63;--line:#27212a;--teal:#00aebe;--teal-pale:#d9f3ef;--ochre:#805d20;--ochre-pale:#fff09d;--red:#a92338;--red-pale:#ffbdc2;font-family:Arial,Helvetica,sans-serif}body{background-color:var(--paper);background-image:radial-gradient(#1f182c22 .75px,transparent .75px);background-size:7px 7px}.brand{font-family:Georgia,"Times New Roman",serif}.mark{border:1.5px solid var(--line);border-radius:0;color:var(--ink);background:#ff71ce;box-shadow:3px 3px 0 #00d9e8;transform:rotate(-4deg)}.intro h1,.finding-head h2,.limits h2{font-family:Georgia,"Times New Roman",serif;font-weight:700}.notice{border:1.5px solid var(--line);border-radius:0;color:var(--ink);background:#fff09d;box-shadow:3px 3px 0 var(--line)}.file-meta div,.finding,.limits{border:1.5px solid var(--line);border-radius:0;background:var(--surface);box-shadow:4px 4px 0 var(--line)}.finding.issue{border-left:6px solid var(--red)}.finding.review{border-left:6px solid #e69323}.finding.clear{border-left:6px solid #2c8973}.status{border-radius:0;background:#00d9e8}.review .status{color:#4c3916;background:#fff09d}.issue .status{color:#531721;background:#ffbdc2}.clear .status{color:#123e35;background:#d9f3ef}.evidence{border-radius:0;background:#e2d9bd}.ai-note{border-radius:0;color:#29232a;background:#dff3ee}@media(max-width:600px){.finding{box-shadow:3px 3px 0 var(--line)}}@media print{body{background:#fff;background-image:none}.finding,.file-meta div,.limits{box-shadow:none}}
  </style>
</head>
<body>
  <main class="page">
    <header class="masthead"><div class="brand"><span class="mark">NP</span><span>Notebook Preflight</span></div><span class="mast-meta">Local portfolio MVP · generated ${escapeHtml(report.generated_at)}</span></header>
    <section class="intro"><p class="eyebrow">Pre-submission review</p><h1>Review report</h1><p class="meta">${escapeHtml(report.profile_name)} · ${escapeHtml(report.profile_id)} · version ${escapeHtml(report.profile_version)}</p><p class="meta">${escapeHtml(report.profile_source_note || "Synthetic practice profile")}</p></section>
    <div class="notice"><span class="notice-icon" aria-hidden="true">!</span><div><b>A practice review, not an official verdict.</b> This profile is synthetic. Notebook executed: no. This report does not prove safety, rule compliance, successful execution, or absence of leakage.</div></div>
    <dl class="file-meta"><div><dt>Notebook</dt><dd>${escapeHtml(report.notebook_name)}</dd></div><div><dt>Submission</dt><dd>${escapeHtml(report.submission_name || "Not supplied")}</dd></div></dl>
    <section aria-label="Review findings">${cards}</section>
    <section class="limits"><h2>Limitations</h2><ul>${report.limitations.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul></section>
    <footer class="footer"><span>Notebook Preflight · synthetic fixtures only</span><span>Customer demand not validated · no notebook execution</span></footer>
  </main>
</body>
</html>`;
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
