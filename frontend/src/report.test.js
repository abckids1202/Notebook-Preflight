import { describe, expect, it } from "vitest";
import { reportHtml, reportPayload } from "./report.js";

const result = {
  profile_id: "PROFILE-SYN-001",
  profile_version: "1.0.0",
  profile_name: "Synthetic Practice Profile",
  profile_source_note: "Fictional practice rules",
  notebook_executed: false,
  findings: [{
    id: "signal-1", check_name: "Possible signal", severity: "medium", status: "needs_coach_review",
    category: "heuristic", evidence_location: "notebook.ipynb#cell:0", evidence: "<script>alert('x')</script>",
    requirement_id: "PROFILE-SYN-001.network_allowed", suggested_next_step: "Review it.",
    limitation: "Static text is not proof.", coach_decision: "unresolved", coach_note: "",
  }],
};

describe("local report export", () => {
  it("preserves decisions and states notebook execution and validation limits", () => {
    const payload = reportPayload(result, "practice.ipynb", "submission.csv", {
      "signal-1": { decision: "accepted", note: "Checked locally" },
    });
    expect(payload.findings[0].coach_decision).toBe("accepted");
    expect(payload.findings[0].coach_note).toBe("Checked locally");
    expect(payload.notebook_executed).toBe(false);
    expect(payload.customer_validation_evidence).toBe(false);
    expect(payload.limitations.join(" ")).toContain("absence of leakage");
  });

  it("escapes notebook content in the print-friendly HTML report", () => {
    const html = reportHtml(reportPayload(result, "<name>.ipynb", null, {
      "signal-1": { decision: "accepted", note: "Checked locally" },
    }));
    expect(html).toContain("&lt;script&gt;");
    expect(html).not.toContain("<script>alert");
    expect(html).toContain("This profile is synthetic");
    expect(html).toContain('class="masthead"');
    expect(html).toContain('aria-label="Review findings"');
    expect(html).toContain("@media print");
    expect(html).toContain("Checked locally");
    expect(html).toContain("Coach decision");
  });
});
