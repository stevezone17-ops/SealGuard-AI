# Accessibility review

Automated browser coverage includes keyboard activation of Skip to content, main-content focus, visible focus outlines, native navigation search tab order, reduced-motion media behavior and absence of custom modal dialogs. Authenticated workflows verify focus transfer into work-order editing and back to the operational heading after saves. File-input DOM focus is retained after programmatic file selection. These are automated actions, not human tests of the native OS file picker.

Axe WCAG 2 A/AA checks cover research landing/overview, model comparison, sensor visualization, unavailable inspection, authenticated module navigation, maintenance forms and the account/workspace workflow. Tables have captions and scoped headers; horizontally scrolling regions are keyboard focusable. Charts expose units, observed-value tables, missing-data descriptions and non-probability threshold/heatmap legends. Field labels and role-based disabled actions remain explicit. No full WCAG certification is claimed.

The application uses native forms/details and no custom modal dialog; custom-dialog focus trapping is therefore not applicable. Native browser/file-picker return focus and assistive-technology usability still require human review. Reduced-motion CSS disables transitions and smooth scrolling. Long identifiers and forms wrap within narrow layouts; data tables scroll internally.

Human review status: **pending**. Use the [human checklist](PHASE_7_HUMAN_ACCESSIBILITY_CHECKLIST.md). Reviewer identity, date, browser/tool and observed issues must come from the reviewer. A pending checklist is not a pass. The PR remains draft until essential human acceptance is resolved.

Actual automated test counts and evidence paths are recorded in [completion report](PHASE_7_COMPLETION.md). Before/after review screenshots are in docs/assets/phase7-final; raw browser outputs remain in ignored data/phase7-final5-*.
