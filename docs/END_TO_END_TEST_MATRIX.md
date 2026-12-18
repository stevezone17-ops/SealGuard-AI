# End-to-end matrix

| Workflow | Existing specification | Phase 9 status |
| --- | --- | --- |
| Registration/login/logout and errors | auth-redesign.spec.ts | 6 desktop/mobile checks passed |
| Workspace/assets, work orders | workspace.spec.ts | 2 desktop/mobile checks passed |
| Evidence, attribution, investigation, recommendations | intelligence.spec.ts | 2 desktop/mobile genuine-model checks passed |
| Research models, vision, monitoring and accessible tables | research browser specs | 18 desktop/mobile checks passed including four security checks |
| Real broker → browser | MQTT benchmark spec | Desktop passed; mobile intentionally skipped; 24 actual timing samples |

Desktop/mobile and automated Axe checks are distinct from owner review. Human
keyboard/screen-reader and usability acceptance remains postponed. PRs 8/9 remain
draft/unmerged; this phase must not mark that review completed.
