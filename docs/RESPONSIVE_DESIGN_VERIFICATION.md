# Responsive design verification

Research overview production tests exercise 360, 768, 1280 and 1920 pixel widths with a 900 pixel viewport height. Desktop Edge and Pixel 7 emulation exercise navigation, charts, inspection, fleet pagination, asset details and maintenance. Authenticated module navigation asserts no horizontal page overflow and runs Axe on each visited module.

Navigation wraps into labeled native links. Tables retain a focusable internal scroll region; chart SVGs use responsive viewBoxes and independent labeled unit axes. Forms constrain inputs/selects/textareas to their container width. Long identifiers, timestamps and account labels wrap. Editing work orders focuses the form; saving restores focus to its heading. Reduced-motion behavior is tested through browser media emulation.

Representative screenshots were captured for the reproduced Phase 6 baseline and current UI under equivalent desktop/mobile configurations. See docs/assets/phase7-final and [performance benchmark](FRONTEND_PERFORMANCE_BENCHMARK.md). These are actual local browser captures, not design mockups. Browser automation does not establish physical-device or human assistive-technology acceptance; those statuses are tracked separately in the [human checklist](PHASE_7_HUMAN_ACCESSIBILITY_CHECKLIST.md).
