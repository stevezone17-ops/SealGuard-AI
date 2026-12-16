# Industrial design system

Graphite surfaces use slate borders and restrained teal signals.
industrial.css owns shared colors, chart palette, spacing, focus and
control treatment. Typography uses a local sans-serif stack and tabular
measurements. Radii are four pixels. Status is always expressed in text.
The application retains existing dependencies.

## Authentication surfaces

Authentication uses a full-height dark split layout above 767px and compact brand header with a single form column below it. Background #101a20, brand #14232b, primary text #edf3f5, secondary #a9b8bf and action #8cdbcc preserve the industrial palette. Inputs/actions are 48px high with 3px corners; focus outlines use #b6f1e4. The original inline SVG is a labeled conceptual hydraulic circuit, not live equipment data. No new dependencies or external fonts are used. Auth-only CSS avoids dashboard restyling. Native email/length validation, explicit password labels, visibility toggle state and polite request feedback remain accessible. Password confirmation is client-only and excluded from the request payload. Registration deliberately retains neutral duplicate responses to prevent account enumeration.
