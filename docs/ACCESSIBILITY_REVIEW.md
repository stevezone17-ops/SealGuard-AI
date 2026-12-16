# Accessibility review

Automated browser coverage includes keyboard activation of Skip to content, main-content focus, visible focus outlines, native navigation search tab order, reduced-motion media behavior and absence of custom modal dialogs. Authenticated workflows verify focus transfer into work-order editing and back to the operational heading after saves. File-input DOM focus is retained after programmatic file selection. These are automated actions, not human tests of the native OS file picker.

Axe WCAG 2 A/AA checks cover research landing/overview, model comparison, sensor visualization, unavailable inspection, authenticated module navigation, maintenance forms and the account/workspace workflow. Tables have captions and scoped headers; horizontally scrolling regions are keyboard focusable. Charts expose units, observed-value tables, missing-data descriptions and non-probability threshold/heatmap legends. Field labels and role-based disabled actions remain explicit. No full WCAG certification is claimed.

The application uses native forms/details and no custom modal dialog; custom-dialog focus trapping is therefore not applicable. Native browser/file-picker return focus and assistive-technology usability still require human review. Reduced-motion CSS disables transitions and smooth scrolling. Long identifiers and forms wrap within narrow layouts; data tables scroll internally.

Human review status: **pending**. Use the [human checklist](PHASE_7_HUMAN_ACCESSIBILITY_CHECKLIST.md). Reviewer identity, date, browser/tool and observed issues must come from the reviewer. A pending checklist is not a pass. The PR remains draft until essential human acceptance is resolved.

Actual automated test counts and evidence paths are recorded in [completion report](PHASE_7_COMPLETION.md). Before/after review screenshots are in docs/assets/phase7-final; raw browser outputs remain in ignored data/phase7-final5-*.

## Work-order asset selection usability fix

Both the workspace console and dedicated maintenance module use a shared required native select showing asset names and codes, submitting internal IDs. Workspace-scoped server search and paging provide access beyond the first 20 assets. Loading, empty and failure states are announced; changing search/page clears selection. Native keyboard navigation and browser required-field validation are retained. Request failures explain validation, authorization and unavailable records without exposing backend details.

Regression coverage includes the labeled native control, safe error messages, PostgreSQL creation using fleet results, rejection of display names and cross-workspace assets, and unauthorized lookup/creation. Human assistive-technology review remains pending; PR #8 stays draft.

Verification: 15 frontend unit tests, four PostgreSQL maintenance/fleet tests and two full authenticated desktop/mobile browser workflows passed. Browser regression checks keyboard selection, submitted/returned asset IDs, a validation-error response, successful persistence and Axe checks. ESLint, TypeScript, production build, Ruff and diff whitespace checks passed. Browser evidence: ignored data/workorder-browser-retry.log. These automated checks do not replace pending human review.

## Expanded automated review — 2026-12-17

Axe scans now include wcag2a, wcag2aa, wcag21a, wcag21aa and wcag22aa tags, with additional registration and work-order validation-error scans. Authenticated desktop/mobile workflows passed, including navigation, native asset selection by keyboard, save/edit focus, responsive overflow and all scanned module/forms states. No automated accessibility violations were found in these authenticated scans. These scans do not certify complete WCAG conformance: screen-reader speech, OS dialogs, perceptual usability and all possible data states are outside this coverage.

Human review remains pending. At http://127.0.0.1:3190/account/login, use a test workspace and complete the linked human checklist. Specifically: keyboard the entire account/work-order flow (including search and paging the asset choices), listen to screen-reader labels/loading/error/save announcements, inspect browser zoom at 200% and 400%, use OS high contrast and reduced motion, navigate wide tables/chart descriptions, and open/cancel the real OS image file picker. Record browser/assistive-technology versions, date, pass/fail per item and any problematic route/control. PR #8 stays draft.

Final research-mode run: 14 passed, four mode-specific skips; authenticated mode: two passed. Scanned states reported zero Axe violations, so no additional UI corrections were needed. Research checks include keyboard skip/focus/navigation/reduced-motion, landing/dashboard/module navigation, sensor charts, model comparison and visual inspection. Evidence is local ignored data/accessibility-research-final.log and data/accessibility-authenticated.log; the initial concurrent-output artifact failure was discarded and rerun in a separate output directory. ESLint and TypeScript passed. Automated tools still require manual review for rules they cannot determine.

## Redesigned authentication review

Both pages passed automated Axe scans at seven widths (1920/1440/1280/1024/768/390/360), native password visibility checks, mismatch validation/focus, and full real PostgreSQL account/workspace workflows. An ambiguous password label introduced by the visibility button was corrected with an explicit input accessible name. Screenshots of desktop and mobile were visually inspected. Reduced-motion emulation and effective-viewport reflow are automated checks, not human OS preference or actual browser zoom tests. Human keyboard comfort, screen-reader speech, high contrast, actual 200%/400% zoom and native file picker checks remain pending as listed above. No human checks are marked passed.
