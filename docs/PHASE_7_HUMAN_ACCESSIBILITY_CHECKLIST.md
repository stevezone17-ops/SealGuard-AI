# Human accessibility review checklist

Status: **not yet performed by a human**. Browser automation is documented separately. Record reviewer, date, browser, assistive technology (if used), and any failing route/control below. A pending checklist is not a pass.

Use the local database-mode preview URL supplied in chat, sign in or create a local account, and select/create a test workspace. Research visualization can be reviewed using the research startup commands in the dashboard guide. Do not use private production information for the review.

The dedicated review preview pauses the embedded background-job worker to avoid consuming unrelated queued jobs. Job execution is tested separately; this does not affect work-order forms or account/workspace review.

| Human check | Procedure | Status |
|---|---|---|
| Keyboard navigation and focus | Use Tab/Shift+Tab from Skip to content through workspace/module navigation. Focus should remain visible and follow visual order; activate links with Enter. | Pending |
| Forms | Create a test asset and work order using only the keyboard. Check labels, errors, assignment, dates, notes and status changes. Confirm focus remains understandable after saving. | Pending |
| Tables and charts | Reach horizontally scrolling tables by keyboard; inspect all columns. Use chart style, window and pan controls; inspect the observed-values table. Check units and missing-data explanations. | Pending |
| Responsive and magnified view | Review at narrow viewport and 200%/400% zoom. Confirm text and controls remain usable and the page itself does not require horizontal scrolling; data tables may scroll internally. | Pending |
| Color/focus perception | Confirm selected route, focused controls, warnings and disabled states are distinguishable. Check in any high-contrast mode you normally use. | Pending |
| File-picker focus | Open the native inspection file picker and cancel with Escape. Confirm focus returns to the file input and further keyboard navigation works. | Pending |
| Dialog management | The application uses no custom modal dialog. Review native browser/file-picker behavior as above; no custom-dialog focus-trap claim is made. | Native review pending |
| Reduced motion | Enable reduced motion in the OS/browser. Confirm navigation and chart controls are comfortable and no essential information depends on animation. | Pending |
| Announcements | If you use a screen reader, inspect headings, labels, chart descriptions, table captions and save/error announcements. Record the exact tool/version and scope; mark unavailable if no reader is used. | Pending |

Reviewer/date/browser: pending.

Observed issues: pending.

Outcome: pending. Report which checks were completed and any issues; do not infer a complete accessibility certification from automated Axe results.

User response during this completion run (2026-12-16): **Not performed yet**. No human check has been marked passed.
