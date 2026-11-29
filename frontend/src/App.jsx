import { useEffect, useMemo, useRef, useState } from "react";
import { getFixture, getFixtures, getHealth, getProfile, reviewSubmission } from "./api.js";
import { downloadFile, reportHtml, reportPayload } from "./report.js";

const MAX_FILE_BYTES = 2 * 1024 * 1024;
const STATUS_LABELS = {
  issue_found: "Issue found",
  no_issue_found: "No issue found by this check",
  not_checked: "Not checked",
  needs_coach_review: "Needs coach review",
};

function StatusIcon({ status }) {
  const glyph = status === "issue_found" ? "!" : status === "no_issue_found" ? "✓" : status === "not_checked" ? "–" : "?";
  return <span className={`status-icon status-${status}`} aria-hidden="true">{glyph}</span>;
}

function App() {
  const [booting, setBooting] = useState(true);
  const [bootError, setBootError] = useState("");
  const [profile, setProfile] = useState(null);
  const baseProfile = useRef(null);
  const inputModeRef = useRef("demo");
  const modeEpochRef = useRef(0);
  const fixtureRequestRef = useRef(0);
  const notebookInputRef = useRef(null);
  const submissionInputRef = useRef(null);
  const [health, setHealth] = useState(null);
  const [fixtures, setFixtures] = useState([]);
  const [inputMode, setInputMode] = useState("demo");
  const [syntheticFilesConfirmed, setSyntheticFilesConfirmed] = useState(false);
  const [profileId, setProfileId] = useState("");
  const [sampleId, setSampleId] = useState("");
  const [fixtureCaseId, setFixtureCaseId] = useState(null);
  const [notebook, setNotebook] = useState(null);
  const [submission, setSubmission] = useState(null);
  const [availableFiles, setAvailableFiles] = useState(null);
  const [fileError, setFileError] = useState("");
  const [apiError, setApiError] = useState("");
  const [running, setRunning] = useState(false);
  const [result, setResult] = useState(null);
  const [decisions, setDecisions] = useState({});
  const [aiConsent, setAiConsent] = useState(false);
  const [notice, setNotice] = useState("");

  useEffect(() => {
    let active = true;
    Promise.all([getHealth(), getProfile(), getFixtures()])
      .then(([service, selectedProfile, sampleCases]) => {
        if (!active) return;
        setHealth(service);
        setProfile(selectedProfile);
        baseProfile.current = selectedProfile;
        setProfileId(selectedProfile.profile_id);
        setFixtures(sampleCases.cases);
      })
      .catch((error) => active && setBootError(error.message))
      .finally(() => active && setBooting(false));
    return () => { active = false; };
  }, []);

  const flaggedCount = useMemo(
    () => result?.findings.filter((finding) => ["issue_found", "needs_coach_review"].includes(finding.status)).length || 0,
    [result],
  );

  async function readLocalFile(file, expectedExtension, setter, label) {
    const modeEpoch = modeEpochRef.current;
    setFileError("");
    setApiError("");
    setResult(null);
    setDecisions({});
    setFixtureCaseId(null);
    setAvailableFiles(null);
    if (baseProfile.current) setProfile(baseProfile.current);
    setSampleId("");
    setAiConsent(false);
    if (!file) {
      setter(null);
      return;
    }
    if (!file.name.toLowerCase().endsWith(expectedExtension)) {
      setter(null);
      setFileError(`${label} must use the ${expectedExtension} file format.`);
      return;
    }
    if (file.size > MAX_FILE_BYTES) {
      setter(null);
      setFileError(`${label} exceeds the 2 MB limit.`);
      return;
    }
    try {
      const text = await file.text();
      if (inputModeRef.current !== "local" || modeEpochRef.current !== modeEpoch) return;
      setter({ name: file.name, text });
    } catch {
      if (inputModeRef.current !== "local" || modeEpochRef.current !== modeEpoch) return;
      setter(null);
      setFileError(`Could not read ${label.toLowerCase()}. Try another file.`);
    }
  }

  function changeInputMode(nextMode) {
    if (nextMode === inputMode) return;
    inputModeRef.current = nextMode;
    modeEpochRef.current += 1;
    fixtureRequestRef.current += 1;
    setInputMode(nextMode);
    setSampleId("");
    setFixtureCaseId(null);
    setNotebook(null);
    setSubmission(null);
    setAvailableFiles(null);
    setFileError("");
    setApiError("");
    setNotice("");
    setResult(null);
    setDecisions({});
    setAiConsent(false);
    setSyntheticFilesConfirmed(false);
    if (baseProfile.current) {
      setProfile(baseProfile.current);
      setProfileId(baseProfile.current.profile_id);
    }
  }

  function chooseSample(caseId) {
    fixtureRequestRef.current += 1;
    setSampleId(caseId);
    setFixtureCaseId(null);
    setNotebook(null);
    setSubmission(null);
    setAvailableFiles(null);
    setProfile(baseProfile.current);
    setProfileId(baseProfile.current?.profile_id || "");
    setResult(null);
    setDecisions({});
    setAiConsent(false);
    setFileError("");
    setApiError("");
    setNotice("");
  }

  async function loadSample() {
    if (!sampleId) return;
    const selectedCaseId = sampleId;
    const requestId = ++fixtureRequestRef.current;
    const modeEpoch = modeEpochRef.current;
    setFileError("");
    setApiError("");
    setNotice("");
    setResult(null);
    setDecisions({});
    setAiConsent(false);
    try {
      const sample = await getFixture(selectedCaseId);
      if (inputModeRef.current !== "demo" || modeEpochRef.current !== modeEpoch || fixtureRequestRef.current !== requestId) return;
      if (sample.profile) setProfile(sample.profile);
      if (sample.profile_id) setProfileId(sample.profile_id);
      setNotebook({ name: sample.notebook_name, text: sample.notebook_text });
      setSubmission(sample.submission_text == null ? null : { name: sample.submission_name, text: sample.submission_text });
      setAvailableFiles(sample.available_files);
      setFixtureCaseId(sample.case_id);
      setNotice(`${sample.case_id} loaded as a synthetic practice case. Its expected label is not shown here.`);
    } catch (error) {
      if (inputModeRef.current !== "demo" || modeEpochRef.current !== modeEpoch || fixtureRequestRef.current !== requestId) return;
      setApiError(error.message);
    }
  }

  async function runChecks(event) {
    event.preventDefault();
    setApiError("");
    setNotice("");
    setResult(null);
    setDecisions({});
    if (inputMode === "demo" && !fixtureCaseId) {
      setApiError("Choose and load a bundled synthetic example before running checks.");
      return;
    }
    if (inputMode === "local" && !syntheticFilesConfirmed) {
      setApiError("Confirm that the selected local files are synthetic before running checks.");
      return;
    }
    if (!profileId || !notebook) {
      setApiError(inputMode === "demo" ? "Load a bundled synthetic notebook before running checks." : "Select a synthetic notebook before running checks.");
      return;
    }
    setRunning(true);
    try {
      const payload = await reviewSubmission({
        profile_id: profileId,
        fixture_case_id: inputMode === "demo" ? fixtureCaseId : null,
        notebook_name: notebook.name,
        notebook_text: notebook.text,
        submission_name: submission?.name || null,
        submission_text: submission?.text ?? null,
        available_files: availableFiles,
        ai_opt_in: Boolean(health?.ai_configured && aiConsent),
      });
      if (payload.error) throw new Error(payload.error);
      setResult(payload);
      setNotice(`Checks finished. ${flagCount(payload.findings)} result${flagCount(payload.findings) === 1 ? "" : "s"} need attention or human review.`);
    } catch (error) {
      setApiError(error.message || "The local review could not be completed.");
    } finally {
      setRunning(false);
    }
  }

  function flagCount(findings = []) {
    return findings.filter((finding) => ["issue_found", "needs_coach_review"].includes(finding.status)).length;
  }

  function updateDecision(findingId, field, value) {
    setDecisions((current) => ({
      ...current,
      [findingId]: { decision: "unresolved", note: "", ...current[findingId], [field]: value },
    }));
  }

  function exportReport(kind) {
    if (!result) return;
    const report = reportPayload(result, notebook?.name, submission?.name, decisions);
    if (kind === "json") {
      downloadFile("notebook-preflight-report.json", JSON.stringify(report, null, 2), "application/json");
    } else {
      downloadFile("notebook-preflight-report.html", reportHtml(report), "text/html;charset=utf-8");
    }
  }

  if (booting) {
    return <div className="boot-screen"><div className="loader" /><p>Starting your local review space…</p></div>;
  }

  if (bootError) {
    return (
      <main className="boot-screen boot-error">
        <div className="brand-mark">NP</div>
        <h1>Local service unavailable</h1>
        <p>{bootError}</p>
        <p className="muted">Start the FastAPI service on 127.0.0.1:8000, then reload this page.</p>
      </main>
    );
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="#top" aria-label="Notebook Preflight home">
          <span className="brand-mark">NP</span>
          <span className="brand-copy"><strong>Notebook Preflight</strong><small>Local review workspace</small></span>
        </a>
        <div className="topbar-right">
          <span className="local-chip"><span className="live-dot" /> Local session</span>
          <button className="icon-button" type="button" aria-label="About this review" onClick={() => setNotice("Files are processed locally by default. If AI is configured and you opt in, short redacted signal excerpts go to that provider. Notebook cells are never executed, and the app does not persist files.")}>i</button>
        </div>
      </header>

      <main id="top" className="page-wrap">
        <section className="hero">
          <div className="hero-copy">
            <p className="eyebrow"><span className="sparkle">✦</span> Pre-submission review</p>
            <h1>Catch the checkable<br className="desktop-break" /> details before sign-off.</h1>
            <p className="hero-subtitle">Review notebook structure and a supplied output against one synthetic practice profile. Every result shows its evidence and its limits.</p>
          </div>
          <div className="hero-stamp"><span className="stamp-icon">⌁</span><span>Practice mode<br /><b>synthetic only</b></span></div>
        </section>

        <div className="safety-banner" role="note">
          <span className="safety-icon">!</span>
          <p><strong>This is a review aid, not a verdict.</strong> Use synthetic files only in this MVP. Do not use real student or active competition material. It does not prove safety, rule compliance, clean execution, or absence of leakage. Notebook code is read as text and is never run.</p>
        </div>

        <div className="workspace-grid">
          <section className="review-panel panel" aria-labelledby="review-title">
            <div className="panel-heading">
              <div><p className="step-label">01 <span>·</span> Configure review</p><h2 id="review-title">Choose a review mode</h2></div>
              <span className="required-note">Synthetic only</span>
            </div>

            <div className="mode-switch" role="group" aria-label="Review mode">
              <button type="button" aria-pressed={inputMode === "demo"} disabled={running} onClick={() => changeInputMode("demo")}>Synthetic fixture demo</button>
              <button type="button" aria-pressed={inputMode === "local"} disabled={running} onClick={() => changeInputMode("local")}>Local synthetic files</button>
            </div>

            <form onSubmit={runChecks}>
              {inputMode === "demo" ? (
                <section className="input-mode" aria-labelledby="demo-mode-title">
                  <h3 id="demo-mode-title">Built-in synthetic demo</h3>
                  <p>Start here for a portfolio walkthrough. It uses only a bundled <code>SYN-###</code> fixture and never opens a file picker.</p>
                  <label className="field-label" htmlFor="fixture-select">Synthetic example</label>
                  <div className="sample-controls">
                    <select id="fixture-select" aria-label="Choose a synthetic example" value={sampleId} disabled={running} onChange={(event) => chooseSample(event.target.value)}>
                      <option value="">Choose case…</option>
                      {fixtures.map((sample) => <option key={sample.case_id} value={sample.case_id}>{sample.case_id} · {sample.title}</option>)}
                    </select>
                    <button type="button" className="secondary-button" onClick={loadSample} disabled={!sampleId || running}>Load fixture</button>
                  </div>
                  {fixtureCaseId && <div className="inline-notice" role="status">{fixtureCaseId} is loaded from the synthetic corpus. Expected labels are hidden during review.</div>}
                </section>
              ) : (
                <section className="input-mode" aria-labelledby="local-mode-title">
                  <h3 id="local-mode-title">Separate local-file review</h3>
                  <div className="local-file-warning" role="note"><strong>Synthetic files only.</strong> Do not select real student, personal, licensed, or active competition material. This confirmation is an instruction, not a technical way to verify file contents.</div>
                  <label className="synthetic-confirm">
                    <input type="checkbox" checked={syntheticFilesConfirmed} disabled={running} onChange={(event) => {
                      const confirmed = event.target.checked;
                      modeEpochRef.current += 1;
                      setSyntheticFilesConfirmed(confirmed);
                      if (!confirmed) {
                        if (notebookInputRef.current) notebookInputRef.current.value = "";
                        if (submissionInputRef.current) submissionInputRef.current.value = "";
                        setNotebook(null);
                        setSubmission(null);
                        setAvailableFiles(null);
                        setResult(null);
                        setDecisions({});
                        setAiConsent(false);
                      }
                    }} />
                    <span>I confirm every file I select here is synthetic and contains no personal or restricted data.</span>
                  </label>
                  <div className="divider"><span>Local notebook</span></div>
                  <label className={`file-drop ${notebook ? "file-ready" : ""} ${!syntheticFilesConfirmed ? "file-disabled" : ""}`} htmlFor="notebook-file">
                    <input ref={notebookInputRef} id="notebook-file" aria-label="Select notebook file" type="file" accept=".ipynb,application/json" disabled={!syntheticFilesConfirmed || running} onChange={(event) => readLocalFile(event.target.files?.[0], ".ipynb", setNotebook, "Notebook")} />
                    <span className="file-icon">{notebook ? "✓" : "↥"}</span>
                    <span className="file-copy"><strong>{notebook ? notebook.name : "Select a notebook"}</strong><small>{notebook ? "Ready for local structural and static checks" : "Choose one .ipynb file · up to 2 MB"}</small></span>
                    <span className="browse-label">Browse</span>
                  </label>
                  <label className={`file-drop file-drop-small ${submission ? "file-ready" : ""} ${!syntheticFilesConfirmed ? "file-disabled" : ""}`} htmlFor="submission-file">
                    <input ref={submissionInputRef} id="submission-file" aria-label="Select submission CSV" type="file" accept=".csv,text/csv" disabled={!syntheticFilesConfirmed || running} onChange={(event) => readLocalFile(event.target.files?.[0], ".csv", setSubmission, "Submission CSV")} />
                    <span className="file-icon file-icon-muted">{submission ? "✓" : "+"}</span>
                    <span className="file-copy"><strong>{submission ? submission.name : "Add a submission CSV"}</strong><small>{submission ? "Selected for exact schema, row and ID checks" : "Optional · up to 2 MB"}</small></span>
                    <span className="browse-label browse-muted">{submission ? "Change" : "Optional"}</span>
                  </label>
                </section>
              )}

              {notice && <div className="inline-notice" role="status">{notice}</div>}
              {fileError && <div className="form-error" role="alert">{fileError}</div>}
              {apiError && <div className="form-error" role="alert">{apiError}</div>}

              {health?.ai_configured ? (
                <label className="consent-row">
                  <input type="checkbox" checked={aiConsent} disabled={running} onChange={(event) => setAiConsent(event.target.checked)} />
                  <span><strong>Optional AI explanation — {aiConsent ? "on" : "off"} for this review</strong><small>Only checked after you opt in. Up to five redacted excerpts from heuristic findings are sent to the configured provider. They can contain sensitive text; never enable this for real material.</small></span>
                </label>
              ) : (
                <div className="ai-disabled"><span className="ai-spark">✦</span><span><strong>AI assistance is off</strong><small>No provider is configured. Deterministic checks work without AI.</small></span></div>
              )}

              <button className="primary-button" type="submit" disabled={!notebook || !profileId || running || (inputMode === "demo" && !fixtureCaseId) || (inputMode === "local" && !syntheticFilesConfirmed)}>
                {running ? <><span className="button-spinner" /> Checking locally…</> : <>Run checks <span aria-hidden="true">→</span></>}
              </button>
              <p className="form-footnote"><span>◉</span> Files are not persisted. AI excerpts are sent only after explicit per-review opt-in.</p>
            </form>
          </section>

          <aside className="side-column">
            <section className="panel profile-card" aria-labelledby="profile-card-title">
              <div className="side-heading"><span className="side-icon">⌘</span><span className="side-kicker">Selected profile</span></div>
              <h2 id="profile-card-title">{profile?.name || "Synthetic Practice Profile"}</h2>
              <p>{profile?.source_note}</p>
              <div className="profile-facts">
                <div><span>Profile ID</span><strong>{profile?.profile_id || "PROFILE-SYN-001"}</strong></div>
                <div><span>Version</span><strong>{profile?.version || "1.0.0"}</strong></div>
                <div><span>Expected output</span><strong>{profile?.expected_output_filename || "submission.csv"}</strong></div>
                <div><span>Required columns</span><strong>{profile?.schema_defined === false ? "Not specified" : profile?.required_columns?.join(", ") || "Not specified"}</strong></div>
                <div><span>Expected rows</span><strong>{profile?.expected_row_count ?? "Not specified"}</strong></div>
                <div><span>Profile date</span><strong>{profile?.last_reviewed || "Synthetic fixture"}</strong></div>
                <div><span>Required files</span><strong>{profile?.required_files?.join(", ") || "None specified"}</strong></div>
                <div><span>Working directory</span><strong>{profile?.working_directory ?? "Not specified"}</strong></div>
              </div>
              <div className="profile-rule"><span className="rule-dot" /><span>{profile?.internet_allowed === null ? "Internet rule not specified" : profile?.internet_allowed ? "Internet allowed in this synthetic profile" : "Internet disabled in this synthetic profile"}</span></div>
              <div className="profile-rule"><span className="rule-dot" /><span>{profile?.installation_allowed === null ? "Package-installation rule not specified" : profile?.installation_allowed ? "Package installation allowed in this synthetic profile" : "Package installation disabled in this synthetic profile"}</span></div>
              <div className="profile-rule"><span className="rule-dot" /><span>Notebook execution is not checked or performed</span></div>
            </section>

            <section className="panel check-list-panel" aria-labelledby="checks-title">
              <div className="side-heading"><span className="side-icon icon-teal">✓</span><span className="side-kicker">What is checked</span></div>
              <h2 id="checks-title">Exact checks, careful signals</h2>
              <ul className="check-list">
                <li><span className="check-exact">✓</span><span><b>Exact</b><small>Notebook structure, CSV columns, row count, supplied IDs</small></span></li>
                <li><span className="check-review">?</span><span><b>Review signals</b><small>Install or network commands, local paths, secret-like text, alignment patterns</small></span></li>
                <li><span className="check-neutral">–</span><span><b>Not checked</b><small>Anything requiring missing rules, files, or execution evidence</small></span></li>
              </ul>
              <div className="tiny-limit">A clean result means only that a specific check found no issue in the supplied evidence.</div>
            </section>
          </aside>
        </div>

        {result && (
          <section className="results-section" aria-labelledby="results-title" aria-live="polite">
            <div className="results-heading">
              <div><p className="step-label">02 <span>·</span> Review results</p><h2 id="results-title">Your review</h2><p className="results-summary">{flaggedCount ? `${flaggedCount} result${flaggedCount === 1 ? "" : "s"} need attention or coach review.` : "Review each check result and its limitation."} No overall readiness score is calculated.</p></div>
              <div className="export-actions"><button className="secondary-button" type="button" onClick={() => exportReport("json")}>Export JSON</button><button className="primary-button export-html" type="button" onClick={() => exportReport("html")}>Print-friendly report <span>↗</span></button></div>
            </div>
            {result.notebook_executed === false && <div className="execution-note"><span>○</span> Notebook cells were read as data only. The app did not execute them.</div>}
            {result.ai_status === "added" && <div className="ai-result-note"><span>✦</span> AI provided optional explanations for existing signals. These suggestions do not change check statuses.</div>}
            {result.ai_status === "not_configured" && <div className="ai-result-note">AI was requested, but no provider is configured. No external request was made.</div>}
            {result.ai_status === "no_eligible_findings" && <div className="ai-result-note">There were no existing review signals for AI to explain. No external request was made.</div>}
            {result.ai_status === "unavailable" && <div className="ai-result-note">The configured AI provider did not return a usable explanation. Deterministic results are unchanged.</div>}
            <div className="findings-list">
              {result.findings.map((finding) => (
                <article className={`finding-card finding-${finding.status}`} key={finding.id}>
                  <div className="finding-main">
                    <StatusIcon status={finding.status} />
                    <div className="finding-body">
                      <div className="finding-title-row"><h3>{finding.check_name}</h3><span className={`category-tag ${finding.category}`}>{finding.category === "heuristic" ? "Static signal" : "Deterministic"}</span><span className="severity-tag">{finding.severity}</span></div>
                      <div className={`status-label label-${finding.status}`}>{STATUS_LABELS[finding.status]}</div>
                      <p className="finding-evidence">{finding.evidence}</p>
                      <div className="evidence-meta"><span>Evidence</span><code>{finding.evidence_location}</code>{finding.requirement_id && <><span>Rule</span><code>{finding.requirement_id}</code></>}</div>
                      <p className="next-step"><b>Suggested next step</b> {finding.suggested_next_step}</p>
                      {finding.ai_explanation && <div className="ai-explanation"><b>AI suggestion · not a verdict</b><p>{finding.ai_explanation}</p><small>Cites: {finding.ai_citations?.join(", ")}</small></div>}
                      <p className="limitation"><b>Limit:</b> {finding.limitation}</p>
                    </div>
                  </div>
                  <div className="coach-review">
                    <label>Coach decision
                      <select aria-label={`Coach decision for ${finding.check_name}`} value={decisions[finding.id]?.decision || "unresolved"} onChange={(event) => updateDecision(finding.id, "decision", event.target.value)}>
                        <option value="unresolved">Unresolved</option><option value="accepted">Accepted</option><option value="dismissed">Dismissed</option>
                      </select>
                    </label>
                    <label className="note-field">Review note
                      <input aria-label={`Review note for ${finding.check_name}`} type="text" maxLength="240" placeholder="Optional note for this report" value={decisions[finding.id]?.note || ""} onChange={(event) => updateDecision(finding.id, "note", event.target.value)} />
                    </label>
                  </div>
                </article>
              ))}
            </div>
            <div className="results-footer">Results describe only the supplied files and synthetic profile. They are not evidence of customer demand or official competition requirements.</div>
          </section>
        )}

        <footer className="footer"><span>Notebook Preflight <b>·</b> synthetic MVP</span><span>Local checks by default <b>·</b> AI by opt-in <b>·</b> no notebook execution <b>·</b> demand unvalidated</span></footer>
      </main>
    </div>
  );
}

export default App;
