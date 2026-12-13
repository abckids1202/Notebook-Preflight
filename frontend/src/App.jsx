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
  const [activeStep, setActiveStep] = useState("setup");
  const [bootError, setBootError] = useState("");
  const [profile, setProfile] = useState(null);
  const baseProfile = useRef(null);
  const inputModeRef = useRef("demo");
  const modeEpochRef = useRef(0);
  const fixtureRequestRef = useRef(0);
  const notebookInputRef = useRef(null);
  const submissionInputRef = useRef(null);
  const resultsHeadingRef = useRef(null);
  const exportHeadingRef = useRef(null);
  const [health, setHealth] = useState(null);
  const [fixtures, setFixtures] = useState([]);
  const [inputMode, setInputMode] = useState("demo");
  const [syntheticFilesConfirmed, setSyntheticFilesConfirmed] = useState(false);
  const [profileId, setProfileId] = useState("");
  const [sampleId, setSampleId] = useState("");
  const [fixtureSearch, setFixtureSearch] = useState("");
  const [fixturePickerOpen, setFixturePickerOpen] = useState(false);
  const [activeFixtureIndex, setActiveFixtureIndex] = useState(0);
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

  useEffect(() => {
    if (activeStep === "findings") resultsHeadingRef.current?.focus();
    if (activeStep === "export") exportHeadingRef.current?.focus();
  }, [activeStep]);

  const flaggedCount = useMemo(
    () => result?.findings.filter((finding) => ["issue_found", "needs_coach_review"].includes(finding.status)).length || 0,
    [result],
  );
  const filteredFixtures = useMemo(() => {
    const query = fixtureSearch.trim().toLocaleLowerCase();
    return fixtures.filter((fixture) => `${fixture.case_id} ${fixture.title}`.toLocaleLowerCase().includes(query));
  }, [fixtures, fixtureSearch]);

  async function readLocalFile(file, expectedExtension, setter, label) {
    const modeEpoch = modeEpochRef.current;
    setFileError("");
    setApiError("");
    setResult(null);
    setActiveStep("setup");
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
    setActiveStep("setup");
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
    setActiveStep("setup");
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

  function clearSample() {
    fixtureRequestRef.current += 1;
    setSampleId("");
    setFixtureSearch("");
    setFixtureCaseId(null);
    setNotebook(null);
    setSubmission(null);
    setAvailableFiles(null);
    setResult(null);
    setDecisions({});
    setAiConsent(false);
    setFileError("");
    setApiError("");
    setNotice("");
    if (baseProfile.current) {
      setProfile(baseProfile.current);
      setProfileId(baseProfile.current.profile_id);
    }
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
      setActiveStep("findings");
      setNotice(`Checks finished. ${flagCount(payload.findings)} result${flagCount(payload.findings) === 1 ? "" : "s"} need attention or human review.`);
    } catch (error) {
      setApiError(error.message || "The review could not be completed.");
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
    const inviteRequired = /invite/i.test(bootError);
    return (
      <main className="boot-screen boot-error">
        <div className="brand-mark">NP</div>
        <p className="eyebrow">Notebook Preflight</p>
        <h1>{inviteRequired ? "Invite required" : "Review service unavailable"}</h1>
        <p role="alert">{bootError}</p>
        <p className="muted">{inviteRequired ? "Open a current invite link. If it has expired, ask the sender to issue a new one." : "For a local demo, start the FastAPI service on 127.0.0.1:8000, then reload this page."}</p>
      </main>
    );
  }

  const stepItems = [
    { id: "setup", number: "01", title: "Setup", description: "Choose synthetic inputs" },
    { id: "findings", number: "02", title: "Findings", description: "Review checks and notes" },
    { id: "export", number: "03", title: "Export", description: "Download your report" },
  ];
  const canViewResults = Boolean(result);
  const hostedDemo = profile?.deployment_mode === "hosted";

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="#top" aria-label="Notebook Preflight home">
          <span className="brand-mark">NP</span>
          <span className="brand-copy"><strong>Notebook Preflight</strong><small>{hostedDemo ? "Invite-only synthetic demo" : "Local review workspace"}</small></span>
        </a>
        <div className="topbar-right">
          <span className="local-chip"><span className="live-dot" /> {hostedDemo ? "Invite-only demo" : "Local session"}</span>
          <button className="icon-button" type="button" aria-label="About this review" onClick={() => setNotice(hostedDemo ? "This hosted demo accepts only the exact bundled synthetic fixtures. Reviews are processed in memory. AI is disabled, and notebook cells are never executed." : "Files are processed locally by default. If AI is configured and you opt in, short redacted signal excerpts go to that provider. Notebook cells are never executed, and the app does not persist files.")}>i</button>
        </div>
      </header>

      <main id="top" className="page-wrap">
        <section className="hero" aria-labelledby="page-title">
          <div className="hero-copy">
            <h1 id="page-title">A clearer last look before sign-off.</h1>
            <p className="hero-subtitle">Check a synthetic notebook and submission.</p>
          </div>
        </section>

        <div className="safety-banner" role="note">
          <p><strong>Synthetic files only.</strong> Not an official verdict. Notebooks are never executed; a clean check does not prove safety, compliance, successful execution, or absence of leakage.</p>
        </div>

        <nav className="stepper" aria-label="Review steps">
          {stepItems.map((step, index) => {
            const isCurrent = activeStep === step.id;
            const isComplete = step.id === "setup" ? Boolean(notebook) : step.id === "findings" ? canViewResults : false;
            const disabled = step.id !== "setup" && !canViewResults;
            return (
              <button
                className={`stepper-item ${isCurrent ? "is-current" : ""} ${isComplete ? "is-complete" : ""}`}
                type="button"
                key={step.id}
                aria-current={isCurrent ? "step" : undefined}
                disabled={disabled}
                onClick={() => setActiveStep(step.id)}
              >
                <span className="step-number">{isComplete && !isCurrent ? "✓" : step.number}</span>
                <span className="step-copy"><strong>{step.title}</strong><small>{step.description}</small></span>
                {index < stepItems.length - 1 && <span className="step-connector" aria-hidden="true" />}
              </button>
            );
          })}
        </nav>

        {notice && <div className="global-notice" role="status">{notice}</div>}

        {activeStep === "setup" && (
          <div className="workspace-grid">
            <section className="review-panel panel" aria-labelledby="review-title">
              <div className="panel-heading">
                <div><p className="step-label">STEP 01 <span>·</span> SETUP</p><h2 id="review-title">Choose what to review</h2><p className="panel-intro">Choose an input, then run checks.</p></div>
                <span className="required-note">Synthetic only</span>
              </div>

              <div className="mode-switch" role="group" aria-label="Review mode">
                <button type="button" aria-pressed={inputMode === "demo"} disabled={running} onClick={() => changeInputMode("demo")}>Fixture demo</button>
                {profile?.local_file_review_enabled !== false && <button type="button" aria-pressed={inputMode === "local"} disabled={running} onClick={() => changeInputMode("local")}>Local synthetic files</button>}
              </div>

              <form onSubmit={runChecks}>
                {inputMode === "demo" ? (
                  <section className="input-mode" aria-labelledby="demo-mode-title">
                    <div className="section-heading"><div><h3 id="demo-mode-title">Choose a practice case</h3></div></div>
                    <label className="field-label" htmlFor="fixture-search">Synthetic example</label>
                    <div className="sample-controls">
                      <div className={`fixture-picker ${fixturePickerOpen ? "is-open" : ""}`}>
                        <div className="fixture-search-wrap">
                          <span className="search-mark" aria-hidden="true">⌕</span>
                          <input id="fixture-search" role="combobox" aria-label="Choose a synthetic example" aria-autocomplete="list" aria-expanded={fixturePickerOpen} aria-controls="fixture-options" aria-activedescendant={fixturePickerOpen && filteredFixtures[activeFixtureIndex] ? `fixture-option-${filteredFixtures[activeFixtureIndex].case_id}` : undefined} placeholder="Search by case ID or condition…" value={fixtureSearch} disabled={running} onFocus={() => setFixturePickerOpen(true)} onChange={(event) => { setFixtureSearch(event.target.value); setActiveFixtureIndex(0); setFixturePickerOpen(true); }} onKeyDown={(event) => {
                            if (event.key === "ArrowDown") { event.preventDefault(); setFixturePickerOpen(true); setActiveFixtureIndex((index) => Math.min(index + 1, filteredFixtures.length - 1)); }
                            else if (event.key === "ArrowUp") { event.preventDefault(); setActiveFixtureIndex((index) => Math.max(index - 1, 0)); }
                            else if (event.key === "Enter" && fixturePickerOpen && filteredFixtures[activeFixtureIndex]) { event.preventDefault(); chooseSample(filteredFixtures[activeFixtureIndex].case_id); setFixturePickerOpen(false); setFixtureSearch(""); }
                            else if (event.key === "Escape") setFixturePickerOpen(false);
                            else if (event.key === "Home" && fixturePickerOpen) { event.preventDefault(); setActiveFixtureIndex(0); }
                            else if (event.key === "End" && fixturePickerOpen) { event.preventDefault(); setActiveFixtureIndex(Math.max(filteredFixtures.length - 1, 0)); }
                          }} />
                          <button className="picker-toggle" type="button" aria-label={fixturePickerOpen ? "Close fixture list" : "Open fixture list"} onClick={() => setFixturePickerOpen((open) => !open)}>{fixturePickerOpen ? "−" : "+"}</button>
                        </div>
                        {fixturePickerOpen && <div className="fixture-options" id="fixture-options" role="listbox" aria-label="Synthetic fixtures">
                          {filteredFixtures.length ? filteredFixtures.map((sample, index) => <button id={`fixture-option-${sample.case_id}`} className={`fixture-option ${sample.case_id === sampleId ? "is-selected" : ""} ${index === activeFixtureIndex ? "is-active" : ""}`} type="button" role="option" aria-selected={sample.case_id === sampleId} key={sample.case_id} onMouseEnter={() => setActiveFixtureIndex(index)} onClick={() => { chooseSample(sample.case_id); setFixturePickerOpen(false); setFixtureSearch(""); }}><span className="fixture-id">{sample.case_id}</span><span className="fixture-name">{sample.title}</span><span className="fixture-option-mark" aria-hidden="true">{sample.case_id === sampleId ? "Selected" : "Open"}</span></button>) : <p className="fixture-empty">No fixtures match that search.</p>}
                        </div>}
                        <div className="fixture-picker-foot"><span>{filteredFixtures.length} of {fixtures.length} cases</span><span>Search ID or condition</span></div>
                      </div>
                      <button type="button" className="secondary-button" onClick={loadSample} disabled={!sampleId || running}>Load fixture</button>
                    </div>
                    {sampleId && <div className="picked-fixture"><span>Selected case</span><code>{sampleId}</code><button type="button" onClick={clearSample} disabled={running}>Clear</button></div>}
                    {fixtureCaseId && <div className="inline-notice" role="status"><span className="notice-check" aria-hidden="true">✓</span>{fixtureCaseId} loaded. Expected labels are hidden during review.</div>}
                    {!fixtureCaseId && <p className="field-help">The fixture demo uses only files bundled with this app.</p>}
                  </section>
                ) : (
                  <section className="input-mode local-input-mode" aria-labelledby="local-mode-title">
                    <div className="section-heading"><span className="section-index">B</span><div><h3 id="local-mode-title">Separate local-file review</h3><p>Select only synthetic practice files that you are allowed to use.</p></div></div>
                    <div className="local-file-warning" role="note"><strong>Synthetic files only.</strong> Do not select real student, personal, licensed, or active competition material. Confirmation cannot verify file contents.</div>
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
                          setActiveStep("setup");
                          setDecisions({});
                          setAiConsent(false);
                        }
                      }} />
                      <span>I confirm every file I select here is synthetic and contains no personal or restricted data.</span>
                    </label>
                    <div className="divider"><span>Notebook file</span><small>Required</small></div>
                    <label className={`file-drop ${notebook ? "file-ready" : ""} ${!syntheticFilesConfirmed ? "file-disabled" : ""}`} htmlFor="notebook-file">
                      <input ref={notebookInputRef} id="notebook-file" aria-label="Select notebook file" type="file" accept=".ipynb,application/json" disabled={!syntheticFilesConfirmed || running} onChange={(event) => readLocalFile(event.target.files?.[0], ".ipynb", setNotebook, "Notebook")} />
                      <span className="file-icon" aria-hidden="true">{notebook ? "✓" : "↥"}</span>
                      <span className="file-copy"><strong>{notebook ? notebook.name : "Choose a notebook"}</strong><small>{notebook ? "Ready for local structural and static checks" : "One .ipynb file · up to 2 MB"}</small></span>
                      <span className="browse-label">{notebook ? "Change" : "Browse"}</span>
                    </label>
                    <div className="divider"><span>Submission CSV</span><small>Optional</small></div>
                    <label className={`file-drop file-drop-small ${submission ? "file-ready" : ""} ${!syntheticFilesConfirmed ? "file-disabled" : ""}`} htmlFor="submission-file">
                      <input ref={submissionInputRef} id="submission-file" aria-label="Select submission CSV" type="file" accept=".csv,text/csv" disabled={!syntheticFilesConfirmed || running} onChange={(event) => readLocalFile(event.target.files?.[0], ".csv", setSubmission, "Submission CSV")} />
                      <span className="file-icon file-icon-muted" aria-hidden="true">{submission ? "✓" : "+"}</span>
                      <span className="file-copy"><strong>{submission ? submission.name : "Add a submission CSV"}</strong><small>{submission ? "Selected for exact schema, row, and ID checks" : "Optional · up to 2 MB"}</small></span>
                      <span className="browse-label browse-muted">{submission ? "Change" : "Optional"}</span>
                    </label>
                  </section>
                )}

                {fileError && <div className="form-error" role="alert">{fileError}</div>}
                {apiError && <div className="form-error" role="alert">{apiError}</div>}

                {health?.ai_configured ? (
                  <label className="consent-row">
                    <input type="checkbox" checked={aiConsent} disabled={running} onChange={(event) => setAiConsent(event.target.checked)} />
                    <span><strong>Optional AI explanation — {aiConsent ? "on" : "off"} for this review</strong><small>Only checked after you opt in. Up to five pattern-redacted excerpts from heuristic findings may go to the configured provider. They can contain sensitive text; never enable this for real material.</small></span>
                  </label>
                ) : (
                  <div className="ai-disabled"><span className="ai-spark" aria-hidden="true">✳</span><span><strong>AI assistance is off</strong><small>No provider is configured. Deterministic checks work without AI.</small></span></div>
                )}

                <div className="setup-actions">
                  <button className="primary-button" type="submit" disabled={!notebook || !profileId || running || (inputMode === "demo" && !fixtureCaseId) || (inputMode === "local" && !syntheticFilesConfirmed)}>
                    {running ? <><span className="button-spinner" /> Checking…</> : <>Run checks <span aria-hidden="true">→</span></>}
                  </button>
                  <p className="form-footnote">Files are not persisted by the app. Notebook cells are never executed.</p>
                </div>
              </form>
            </section>

            <aside className="side-column">
              <section className="summary-card" aria-label="Review profile"><span>Using</span><strong>{profile?.name || "Synthetic Practice Profile"}</strong><small>Synthetic profile</small></section>
              <details className="detail-disclosure">
                <summary>Profile details</summary>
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
              </details>
              <details className="detail-disclosure"><summary>Checks included</summary><p>Notebook structure, required files, submission name and CSV schema, row count, supplied IDs, and static review signals.</p><p>Missing evidence stays “not checked.” Static signals need coach review.</p></details>
            </aside>
          </div>
        )}

        {activeStep === "findings" && result && (
          <section className="results-section" aria-labelledby="results-title">
            <div className="stage-heading">
              <div><p className="step-label">STEP 02 <span>·</span> FINDINGS</p><h2 id="results-title" ref={resultsHeadingRef} tabIndex="-1">Your review</h2><p className="stage-intro">{flaggedCount ? `${flaggedCount} result${flaggedCount === 1 ? " needs" : "s need"} attention or coach review.` : "Review each check result and its limitation."} No overall readiness score is calculated.</p></div>
              <div className="stage-actions"><button className="quiet-button" type="button" onClick={() => setActiveStep("setup")}>← Back to setup</button><span className="result-count">{result.findings.length} checks</span></div>
            </div>
            {result.notebook_executed === false && <div className="execution-note"><span aria-hidden="true">○</span> Notebook cells were read as data only. The app did not execute them.</div>}
            {result.ai_status === "added" && <div className="ai-result-note"><span aria-hidden="true">✳</span> AI provided optional explanations for existing signals. These suggestions do not change check statuses.</div>}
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
            <div className="stage-bottom-actions"><button className="primary-button" type="button" onClick={() => setActiveStep("export")}>Continue to export <span aria-hidden="true">→</span></button></div>
          </section>
        )}

        {activeStep === "export" && result && (
          <section className="export-stage" aria-labelledby="export-title">
            <div className="stage-heading">
              <div><p className="step-label">STEP 03 <span>·</span> EXPORT</p><h2 id="export-title" ref={exportHeadingRef} tabIndex="-1">Take your review with you</h2><p className="stage-intro">Choose a format when you are ready. A file is created only after you select an export.</p></div>
              <button className="quiet-button" type="button" onClick={() => setActiveStep("findings")}>← Back to findings</button>
            </div>
            <div className="export-layout">
              <div className="export-card panel">
                <p className="export-overline">YOUR REPORT</p>
                <h3>Evidence, decisions, and limitations</h3>
                <p>The report includes the findings from this review, their evidence and limitations, and any coach decisions and notes you recorded.</p>
                <div className="export-file-list">
                  <div><span className="file-type">JSON</span><span><strong>Structured report</strong><small>For data inspection and technical review.</small></span></div>
                  <div><span className="file-type file-type-html">HTML</span><span><strong>Print-friendly report</strong><small>For reading or printing from a browser.</small></span></div>
                </div>
                <div className="export-actions">
                  <button className="secondary-button" type="button" onClick={() => exportReport("json")}>Export JSON</button>
                  <button className="primary-button export-html" type="button" onClick={() => exportReport("html")}>Print-friendly report <span aria-hidden="true">↗</span></button>
                </div>
              </div>
              <aside className="export-limit panel" aria-label="Report limitations">
                <span className="limit-mark" aria-hidden="true">!</span>
                <h3>Keep the limits attached</h3>
                <p>This is a synthetic practice review, not an official competition verdict. Notebook cells were not executed. A clean check does not prove safety, compliance, successful execution, or absence of leakage.</p>
                <small>Reports may contain filenames, source-derived evidence, and your notes. Save and share them only when appropriate.</small>
              </aside>
            </div>
          </section>
        )}

        <footer className="footer"><span>Notebook Preflight <b>·</b> {hostedDemo ? "invite-only hosted demo" : "local portfolio MVP"}</span><span>Synthetic fixtures <b>·</b> no notebook execution <b>·</b> demand unvalidated</span></footer>
      </main>
    </div>
  );
}

export default App;
