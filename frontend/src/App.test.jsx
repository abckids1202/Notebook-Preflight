import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import App from "./App.jsx";

const api = vi.hoisted(() => ({
  getHealth: vi.fn(), getProfile: vi.fn(), getFixtures: vi.fn(), getFixture: vi.fn(), reviewSubmission: vi.fn(),
}));
const report = vi.hoisted(() => ({ downloadFile: vi.fn() }));

vi.mock("./api.js", () => api);
vi.mock("./report.js", async (importOriginal) => ({ ...(await importOriginal()), downloadFile: report.downloadFile }));

const notebookText = JSON.stringify({ cells: [], metadata: {}, nbformat: 4, nbformat_minor: 5 });

beforeEach(() => {
  vi.clearAllMocks();
  api.getHealth.mockResolvedValue({ ok: true, ai_configured: false });
  api.getProfile.mockResolvedValue({
    profile_id: "PROFILE-SYN-001", version: "1.0.0", name: "Synthetic Practice Profile",
    last_reviewed: "2026-11-29", source_note: "Fictional requirements", expected_output_filename: "submission.csv", required_columns: ["id", "prediction"],
  });
  api.getFixtures.mockResolvedValue({ cases: [{ case_id: "SYN-001", title: "Clean control" }] });
  api.getFixture.mockResolvedValue({
    case_id: "SYN-001", notebook_name: "notebook.ipynb", notebook_text: notebookText,
    submission_name: "submission.csv", submission_text: "id,prediction\nrow-001,0\n",
    available_files: ["data/required.csv", "outputs/submission.csv"],
    profile: {
      profile_id: "PROFILE-SYN-001", version: "1.0.0", name: "Synthetic Practice Profile",
      last_reviewed: "2026-11-29", source_note: "Fictional requirements", expected_output_filename: "submission.csv",
      required_columns: ["id", "prediction"], schema_defined: true, expected_row_count: 3,
      internet_allowed: false, installation_allowed: false,
    },
  });
  api.reviewSubmission.mockResolvedValue({
    profile_id: "PROFILE-SYN-001", profile_version: "1.0.0", profile_name: "Synthetic Practice Profile",
    notebook_executed: false, ai_status: "not_requested",
    findings: [{
      id: "notebook-structure", check_name: "Notebook structure", severity: "info", status: "no_issue_found",
      category: "deterministic", evidence_location: "notebook.ipynb#document", evidence: "A basic document was parsed.",
      requirement_id: "PROFILE-SYN-001.notebook", suggested_next_step: "Review the limitations.",
      limitation: "A valid structure does not prove it runs.", coach_decision: "unresolved", coach_note: "", ai_explanation: null,
    }],
  });
});

describe("synthetic review workflow", () => {
  it("loads a fixture, runs checks, records a coach decision and exports JSON", async () => {
    const user = userEvent.setup();
    render(<App />);

    expect(await screen.findByText("AI assistance is off")).toBeInTheDocument();
    await user.selectOptions(screen.getByLabelText("Choose a synthetic example"), "SYN-001");
    await user.click(screen.getByRole("button", { name: "Load fixture" }));
    expect(await screen.findByText(/SYN-001 loaded as a synthetic practice case/)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /Run checks/ }));

    expect(await screen.findByRole("heading", { name: "Your review" })).toBeInTheDocument();
    expect(api.reviewSubmission).toHaveBeenCalledWith(expect.objectContaining({
      profile_id: "PROFILE-SYN-001", fixture_case_id: "SYN-001", ai_opt_in: false,
    }));

    await user.selectOptions(screen.getByLabelText("Coach decision for Notebook structure"), "accepted");
    await user.type(screen.getByLabelText("Review note"), "Checked the synthetic profile");
    await user.click(screen.getByRole("button", { name: "Export JSON" }));
    expect(report.downloadFile).toHaveBeenCalledWith(
      "notebook-preflight-report.json", expect.any(String), "application/json",
    );
    const exported = JSON.parse(report.downloadFile.mock.calls[0][1]);
    expect(exported.findings[0].coach_decision).toBe("accepted");
    expect(exported.findings[0].coach_note).toBe("Checked the synthetic profile");

    await user.click(screen.getByRole("button", { name: /Print-friendly report/ }));
    expect(report.downloadFile).toHaveBeenCalledWith(
      "notebook-preflight-report.html", expect.stringContaining("This profile is synthetic"), "text/html;charset=utf-8",
    );
    const htmlCall = report.downloadFile.mock.calls.find(([name]) => name === "notebook-preflight-report.html");
    expect(htmlCall[1]).toContain("accepted");
    expect(htmlCall[1]).toContain("Checked the synthetic profile");
    expect(htmlCall[1]).toContain("Notebook executed: no.");
  });

  it("rejects unsupported local file types with an accessible error", async () => {
    const user = userEvent.setup({ applyAccept: false });
    render(<App />);
    await screen.findByText("AI assistance is off");
    await user.click(screen.getByRole("button", { name: "Local synthetic files" }));
    await user.click(screen.getByLabelText(/I confirm every file I select here is synthetic/));
    const wrongFile = new File(["not a notebook"], "notes.txt", { type: "text/plain" });
    await user.upload(screen.getByLabelText("Select notebook file"), wrongFile);
    expect(await screen.findByRole("alert")).toHaveTextContent("Notebook must use the .ipynb file format.");
    expect(screen.getByRole("button", { name: /Run checks/ })).toBeDisabled();
  });

  it("keeps local-file review separate and requires synthetic confirmation before file selection", async () => {
    const user = userEvent.setup();
    render(<App />);
    await screen.findByText("AI assistance is off");

    expect(screen.getByRole("button", { name: "Synthetic fixture demo" })).toHaveAttribute("aria-pressed", "true");
    expect(screen.queryByLabelText("Select notebook file")).not.toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "Local synthetic files" }));
    expect(screen.queryByLabelText("Choose a synthetic example")).not.toBeInTheDocument();
    const notebookInput = screen.getByLabelText("Select notebook file");
    expect(notebookInput).toBeDisabled();

    await user.click(screen.getByLabelText(/I confirm every file I select here is synthetic/));
    expect(notebookInput).toBeEnabled();
  });

  it("discards a local file read that finishes after synthetic confirmation is withdrawn", async () => {
    const user = userEvent.setup();
    render(<App />);
    await screen.findByText("AI assistance is off");
    await user.click(screen.getByRole("button", { name: "Local synthetic files" }));
    const confirmation = screen.getByLabelText(/I confirm every file I select here is synthetic/);
    await user.click(confirmation);

    let finishRead;
    const pendingText = new Promise((resolve) => { finishRead = resolve; });
    const notebookFile = new File(["pending"], "pending.ipynb", { type: "application/json" });
    Object.defineProperty(notebookFile, "text", { value: vi.fn(() => pendingText) });
    await user.upload(screen.getByLabelText("Select notebook file"), notebookFile);

    await user.click(confirmation);
    await user.click(confirmation);
    finishRead(notebookText);

    expect(await screen.findByText("Select a notebook")).toBeInTheDocument();
    expect(screen.queryByText("pending.ipynb")).not.toBeInTheDocument();
  });

  it("requires a separate per-review opt-in when a provider is configured", async () => {
    api.getHealth.mockResolvedValue({ ok: true, ai_configured: true });
    const user = userEvent.setup();
    render(<App />);
    const consent = await screen.findByLabelText(/Optional AI explanation/);
    expect(consent).not.toBeChecked();

    await user.selectOptions(screen.getByLabelText("Choose a synthetic example"), "SYN-001");
    await user.click(screen.getByRole("button", { name: "Load fixture" }));
    await user.click(screen.getByRole("button", { name: /Run checks/ }));
    expect(api.reviewSubmission).toHaveBeenLastCalledWith(expect.objectContaining({ ai_opt_in: false }));

    await user.click(consent);
    expect(screen.getByText("Optional AI explanation — on for this review")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /Run checks/ }));
    expect(api.reviewSubmission).toHaveBeenLastCalledWith(expect.objectContaining({ ai_opt_in: true }));
  });

  it("shows a backend CSV record-limit error without rendering partial findings", async () => {
    const user = userEvent.setup();
    api.reviewSubmission.mockRejectedValueOnce(
      new Error("The submission CSV exceeds the 10,000-data-record limit."),
    );
    render(<App />);
    await screen.findByText("AI assistance is off");
    await user.selectOptions(screen.getByLabelText("Choose a synthetic example"), "SYN-001");
    await user.click(screen.getByRole("button", { name: "Load fixture" }));
    await user.click(screen.getByRole("button", { name: /Run checks/ }));

    expect(await screen.findByRole("alert")).toHaveTextContent("10,000-data-record limit");
    expect(screen.queryByRole("heading", { name: "Your review" })).not.toBeInTheDocument();
  });
});
