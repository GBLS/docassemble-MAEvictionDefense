# Attorney workflow live regression checks

## December 8, 2026 worksheet cleanup follow-up

Issues #383–385 and #389–391 have local regression coverage in
`test_attorney_worksheet_cleanup.py`. Before marking live verification complete:

- Enter an appearance: confirm BBO and email are required. Switch to ghostwriting
  and confirm both fields hide without blocking submission.
- Finish ordinary Housing Court cases with plaintiff counsel Yes and No, without
  supplying plaintiff or counsel addresses/names. Check service recipient wording,
  cover letter, next steps, and downloads for extra questions or empty punctuation.
- Transfer a District Court case, with and without plaintiff counsel. Confirm the
  transfer notice collects and prints the actual appropriate recipient address.
- Enter, leave blank, and edit a docket number. Confirm the Answer, discovery,
  applicable motions, and transfer notice display the new value after regeneration.
- Compare ordinary entry with `clinic=gbls`: the LegalServer number should only be
  requested by the existing clinic flow, separately from the court docket number.
- Review utility help and confirm the distinct no-written-agreement, common-area,
  and water-billing choices still appear when relevant.

Local evidence and remaining layout limitations are recorded in the ignored
`ENV/worksheet-cleanup-2026-12-08/tracking.txt`. Local checks do not establish a
live interview pass or PDF pagination.

These checks require the updated package on a development docassemble server.
Local Python and DOM checks do not establish that server sessions or exported
documents work. Record the installed revision, interview URL, date, and result
for each row. Preserve failed exports and error screenshots for diagnosis.

## November 3, 2026 browser rerun

The statuses below reflect the supplied browser report, not a live rerun of the
subsequent local fixes. The tested playground was
`https://interviews-dev.gbls.org/interview?i=docassemble.playground128MADE:eviction.yml`.
Its installed revision was not exposed or independently verified. Local HEAD
was `d5e3cc31e363256e6b604d860e54224389e59215` with uncommitted work; that does not
identify the installed source. Evidence remains under the ignored
`ENV/attorney-regression-rerun-2026-11-03/` directory, including `report.txt` and
the fictional exports. The report records 93 Python tests and all three local
JavaScript component groups passing before these fixes.

The aligned worksheet and guided baselines had identical Word text/XML and
matching PDF text/page counts; all 17 combined-PDF pages were pixel-identical.
The original comparison differed in the quiet-enjoyment default until the
selections were explicitly aligned. This establishes output parity for that
fixture, not a clean regression pass for every branch.

## November 3 focused follow-up and remaining fixes

The supplied focused report in
`ENV/attorney-targeted-recheck-2026-11-03/report.txt` confirms D1 and D2 in a
fresh worksheet. Counsel remained No, and the state condo group was never
answered. Final downloads succeeded after changing only the grounds from
no-fault to nonpayment to isolate those branches. Carry those passes forward;
they do not establish no-fault completion. The installed revision remained
unverified. The earlier full matrix was not repeated.

The fresh no-fault case passed the forfeiture step but then requested the hidden
`delay_in_raft` answer. Both remaining bare RAFT conditions in the Answer now
check for nonpayment before reading that answer. Regression coverage renders
both sections with missing and saved answers and the entire no-fault Answer
with nonpayment/fault answers absent, including a discrimination variant.

The section-link handler now recognizes both raw hash links and docassemble's
`javascript:daGoToAnchor(...)` wrapper without evaluating JavaScript. The DOM
test exercises forward/backward links, actual scrolling with the header offset,
focus, unsaved inputs, and prevention of the default handler/submission.

Pagination fixes remove the four empty paragraphs following the Answer's
signature include, combine the cover letter's cc/counsel into one paragraph,
and use single line spacing in Discovery's introductory notice so the privilege
list fits. Its last two list entries also stay together. No text or signature
blocks were removed. NextSteps now says "no later than" the calculated motion
deadline, matching the download screen.

Local Word rendering applied the same layout edits to copies of the supplied
fictional exports. The ghostwriting Answer changed from 6 to 5 pages; the
represented public-housing Answer from 6 to 5; CoverLetter from 2 to 1; Discovery
from 7 to 6. The privilege list is complete on page 1, cc/counsel stay on the
cover letter's first page, and both Answers end with their intended signature
blocks. NextSteps remains one page with the corrected wording. All 18 resulting
pages were rendered to PNG and visually inspected. Before/after copies, scripts,
and `layout-results.json` are under
`ENV/attorney-remaining-fixes-2026-11-03/`. These are local edits to existing
exports, not documents freshly generated by an updated server.

Final local verification for these remaining fixes: 147 Python tests passed
with no skips, all four JavaScript component groups passed, and all four edited
templates passed ZIP integrity, XML parsing, and Jinja syntax checks. Only their
main document XML parts changed. The focused fixture text comparison preserves
all body text except the intended combined cc/counsel line and deadline wording.

Use fictional case details. Leave tenant phone and email blank. Turn off copies,
deadline reminders, and surveys. If an attorney phone is required, use the
reserved fictional number 202-555-0100. Do not submit a legal-help application,
send messages, or file forms. Choose paper signing for the baseline runs.

## Baseline case

Use the same facts and names in worksheet and guided sessions so document
comparison reflects workflow differences. Suggested facts:

- Tenant: Taylor Example; plaintiff: Example Housing LLC; Boston premises.
- Attorney entering an appearance: Morgan Example; fictional office and contact
  details. Use the same attorney details for both baseline runs.
- Nonpayment case in Housing Court, no subsidy, tenancy at will, monthly rent
  $1,500. Use consistent notice, service, entry, and future event dates accepted
  by the current interview. Record the exact dates for the second run.
- Conditions: mice or rats. Notice: written complaint to landlord only.
- Retaliation: select the defense and the written complaint only. No rent
  withholding, agency complaint, or other protected activity in this fixture.
- Security deposit: $1,500; failure to keep it in a separate bank account.
- Custom defense: `TEST ONLY - custom defense check.` Demand a jury trial.
- No discrimination, foreclosure, condominium conversion, or other claims.
- Pick identical discovery requests, custom requests, service method, and
  service date for both runs. Record every non-default selection.

## Test matrix

| Case | Steps and expected result | Status |
| --- | --- | --- |
| Fresh worksheet | Start a new session, select attorney and worksheet, complete the baseline case, and reach downloads without errors. | Reported pass with counsel Yes; intermittent loading stalls recovered by full-page navigation. |
| Saved None | In a visible checkbox group, choose None of the above, save, and reopen from review. None stays checked and Continue works without re-answering. Repeat for conditions, notice/waiver, and deposit violations in suitable cases. | Reported pass. |
| New checkbox group | A fresh unanswered group has no preselected None answer. Selecting a substantive choice stays selected after save/reopen. | Reported pass. |
| Validation recovery | Leave one unrelated required field blank and submit. Correct its validation error; existing None and substantive selections remain intact. | Reported pass. |
| Unsaved edit | Reopen a saved None group, select a substantive option, and use section links. The edit remains, None is unchecked, and the form is not submitted by a section link. | Reported pass for preserving edits; section focus/scroll fails (D4). |
| Save and resume | Save completed worksheet answers, retain the session's resume link, close it, and reopen the same session. Verify names, dates, None selections, defenses, and reviewed discovery choices. Reopen worksheet review and save again. | Reported pass in the final aligned run; reviewed discovery choices retained. |
| Guided factual defaults | In a fresh guided case with conditions and only a written landlord complaint, the retaliation screen must not preselect withholding or an agency complaint. Select only the true fact, save, and reopen. | Reported pass. |
| Represented tenant intake | Complete both worksheet and guided cases entering an appearance. Neither the GBLS intake invitation nor out-of-area legal-help screen appears. | Reported pass in baseline and represented Newton/public-housing case. |
| Ghostwriting intake (#393) | Complete ghostwriting cases in both worksheet and guided modes, inside and outside the service area. Continue through signing, Getting paperwork to your landlord, and downloads without a legal-help eligibility or referral screen. Repeat entering an appearance; confirm tenant/helper intake still appears. | Local routing regression covers both attorney modes, service-area results, and clinic settings; live retest pending. Supersedes the earlier expectation that ghostwriting retains intake. |
| Error feedback | On a development-only error page, open the feedback link in another tab. It reaches the feedback introduction, with no literal template text or encoded `${...}`. Do not submit feedback. Also check the normal footer link. | Partial: footer and configured target pass; actual error-page link untested. |
| Additional tenants | Complete a ghostwriting worksheet with a second signing tenant, then repeat with an attorney entering an appearance. Additional parties appear in the caption; the signing blocks follow the representation choice. | Reported pass for captions/signers; pagination defects remain (D5). |
| Conditional branches | Exercise Boston condominium conversion, alternate premises outside Boston, and subsidy changes. Boston fields follow the premises city and saved answers survive reopening. No hidden required field blocks Continue. | Small-building condo now passes; no-fault reaches a new hidden RAFT dependency (D3), locally fixed and awaiting live retest. Alternate Newton/public-housing edits pass. |
| Document comparison | Complete the identical baseline in a fresh guided session. Download both runs' combined PDFs and all editable Word files. Compare as described below. | Reported pass after explicit alignment of quiet-enjoyment choice; shared layout/instruction defects remain. |

## Hidden-field fixes awaiting live confirmation

Local regression tests render production service labels and the affected Answer
template sections with hidden answers absent. These checks reproduce D1-D3
without substituting different case facts. They also cover saved answers from
previous branches and retain applicable defenses. Run fresh sessions and review
edits against a verified installation of the fixes before marking these closed.

After the initial D1-D3 fixes, the full Python suite passed 114 tests with Node.js on
PATH (no skips), and all three JavaScript component groups passed. All 12
question YAML files and their top-level Python blocks parsed; Answer ZIP
integrity and Jinja syntax checks passed. Independent visual rendering was
attempted then but failed because LibreOffice was unavailable. The later Word
rendering results are recorded above. These results do not close live retests.

| Defect | Required live rerun | Status |
| --- | --- | --- |
| D1: no plaintiff counsel | Ghostwriting, two tenants, counsel No, paper signing. Reach service and downloads without supplying any attorney name; inspect landlord service details. Guided repeat remains optional regression coverage. | Focused browser follow-up passes in isolated nonpayment case. |
| D2: small-building condo conversion | Boston condo conversion, more than three units No, local permit and Boston just-cause choices Yes. Reach downloads without a state violations answer; confirm local claims appear and state claims do not. Saved large-to-small building edits remain additional coverage. | Focused browser follow-up passes in isolated nonpayment case. |
| D3: no-fault | Start a fresh no-fault-only session with two tenants and no subsidy. Reach downloads without answering forfeiture or RAFT or switching grounds. Do not reuse a completed nonpayment session to establish this pass. | Forfeiture step passes live; new RAFT dependency fixed locally, pending live completion. |
| D4: section links | Refresh to load updated JavaScript. Use menu and Back to sections links with unsaved edits; confirm actual scroll position, focus, retained values, and no submit. | Rewritten-link DOM test passes; pending live retest. |
| D5: pagination | Regenerate ghostwriting Answer/CoverLetter/Discovery and represented public-housing Answer; inspect all pages, including the previously isolated privilege item, counsel line, and trailing Answer pages. | Word-rendered fixture copies pass; pending regenerated server PDF check. |
| D6: motion deadline wording | Regenerate NextSteps and compare its motion deadline wording/date with the download screen and motion instructions. | Rendered local copy and template regression pass; pending live retest. |

## Other open findings from the browser report

- D4-D6 remained failing in the focused browser report. Their subsequent local
  fixes and verification are recorded above; server confirmation remains open.
- Decide whether the differing guided/worksheet quiet-enjoyment defaults are
  intentional. Explicitly aligned selections produced matching outputs.
- Electronic signing was verified with two distinct local-device signatures
  after changing the blocked no-fault fixture to nonpayment. The original
  no-fault electronic-signing workflow still needs its own successful run.
- Live custom discovery-request entry and an actual error-page feedback link
  remain unverified. Word layout verification now covers the focused fixtures;
  the original broader export matrix was not independently re-rendered.
  Intermittent loading stalls remain unexplained.

## Output inspection

Inspect every page of both the PDF and the Word output, including optional
motions and notices when generated. Confirm:

- Correct tenant, additional tenants, plaintiff, attorney, court, address, case
  dates, rent, and deposit amount; no stale values from an earlier edit.
- The selected conditions, deposit claim, jury demand, and exact custom defense
  text appear. Unsupported withholding and agency-complaint facts do not appear.
- Reviewed discovery requests, unchecked requests, and custom requests match the
  recorded selections. The service recipient, method, and date are correct.
- Entering an appearance produces the attorney signature block and BBO/contact
  details. Ghostwriting produces the tenant and additional signing tenants'
  blocks. Paper signing has blank signature lines and no electronic signatures.
- In a separate fictional electronic-signing run, only the intended signers'
  signatures appear. No SMS/email signing action is triggered during testing.
- No unresolved template tags, missing text, clipped signatures, blank unexpected
  pages, overlapping text, or broken page breaks appear.
- Worksheet and guided documents express the same selected facts, defenses,
  relief, discovery, and signers. Compare text and checkbox marks, not binary
  file equality; generated timestamps, file metadata, and signature image bytes
  can differ.

For each defect, record the workflow, representation mode, question ID, exact
inputs, expected/actual behavior, and affected exported page. Attach the fictional
PDF/Word outputs to the testing thread so their contents can be inspected here.

## Local checks

Run `python -m pytest -q` with the project's development dependencies and Node.js
on PATH. The JavaScript component checks can also be run with
`node tests/attorney_worksheet.cjs` when Playwright and Chrome are available.
Those DOM checks use a small jQuery event bridge and do not replace live
docassemble validation or save/resume testing.

## Optional rent and no notice (#387/#388)

On the attorney worksheet, leave Tenant rent share blank and continue. The Answer
and intake summary should omit the unknown rent, while an explicitly entered $0
must still appear. Check both ways to report no notice: the eviction-grounds
checkbox and the notice-type dropdown. Neither should require a receipt date or
details about the missing notice. Revisit a saved worksheet with a receipt date,
select no notice, and save: the old date should clear. Switching back to a received
notice should restore the required date. Include nonpayment plus no notice when
checking that shared defense calculations do not ask for the missing date.

## Automatic late motions and custom discovery (#386/#392)

Save a worksheet with an event after Christmas or a holiday weekend. A motion
should be included automatically only after the shared Answer deadline, through
the event date. Move the event into the future and confirm the automatic motion
and its download title disappear. With no event assigned, confirm no date is
requested; the optional motion checkbox can still include a motion explicitly.

On each discovery screen, enter custom requests separated by blank lines. Verify
their exact wording and continuous numbering in the appropriate PDF/DOCX section.
Reopen discovery, edit or clear the text, and regenerate. Confirm removed requests
disappear and worksheet changes preserve the remaining requests. Select enough
standard plus custom interrogatories to exceed 30: submission must stop without
discarding the previously saved requests. Document requests have no such cap.
