# Accessibility review

The browser suite uses Axe WCAG 2 A/AA checks on landing, overview, workspace, model comparison, sensor and unavailable-inspection states. Semantic captions, scoped row/column headers, labels, error/status regions, disabled actions and keyboard-focusable overflow regions are retained. Dark-theme contrast and metric definition-list markup were corrected after actual Axe failures.

Automated keyboard checks activate Skip to content using Tab/Enter and assert main-content focus. Existing inspection tests operate the opacity slider with ArrowRight. Component controls are native buttons and navigation uses native links/details. This is automated keyboard testing; no independent human manual review or screen-reader audit is claimed. Focus and color do not replace text states.

See [accessibility guidelines](ACCESSIBILITY_GUIDELINES.md), [responsive verification](RESPONSIVE_DESIGN_VERIFICATION.md) and [completion report](PHASE_7_COMPLETION.md) for final results and limitations. Axe coverage is not a certification of full WCAG conformance.
