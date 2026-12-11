# Phase 2 engineering record

Phase 1 was merged through [PR #1](https://github.com/stevezone17-ops/SealGuard-AI/pull/1)
at `f76935b`. Its 12 milestone commits were verified before branching.
The Phase 2 branch is `feature/phase2-data-pipeline`.

| Push | Scope | Verified remote commit |
| ---: | --- | --- |
| 1 | Infrastructure | fab58fce4b31bd50e1422b629ede14d26aaa3617 |
| 2 | Hydraulic acquisition | c2974be2b53a6ad8769fb9334c2eca16d65697b5 |
| 3 | AI4I integration | b27f6a837bee836c1df232b641c3c44530a583e6 |
| 4 | Visual ingestion | 7ccdb1cf0b2b3a46de980e060b200f47640dce38 |
| 5 | Quality reports | 55742c9a931f38ca716e8bd34559e9b8059518c5 |
| 6 | Reproducible EDA | 67b280c735e13660a0e7020b0b5a3bb2268b198d |
| 7 | Sensor and tabular features | 921a6ced8121bc7ee4304ecd0361ad711fb25748 |
| 8 | Image preprocessing | 68b7c1aae08c53fa2f0a674f46dcc7b43b01e694 |
| 9 | Splits and leakage checks | c2083b3cee92a9911d51394c9ce62eba6681ac40 |
| 10 | Integration and readiness | See enclosing commit and pull request |

A separate verified follow-up at `25ca457a6297c35bd62a6b56686a005599c99afa`
fixed hydraulic validation memory use.

| Dataset | Observed scope | Train | Validation | Test |
| --- | --- | ---: | ---: | ---: |
| Hydraulic | 2,205 cycles, 17 channels and 5 labels | 1,323 | 441 | 441 |
| AI4I | 10,000 rows and 14 columns | 6,000 | 2,000 | 2,000 |
| MVTec AD | Publisher import pending | — | — | — |
| O-ring | Collection pending | — | — | — |

Both UCI datasets passed structural and integrity validation. Five hydraulic
channels triggered discontinuity warnings. AI4I had no duplicates or missing
values, and 27 aggregate and failure-mode disagreements. Publishable evidence,
feature methods and limitations are linked below. Local generated charts,
dataset contents and processed features remain outside Git.

- [Acquisition, storage and licenses](DATASET_ACQUISITION_GUIDE.md)
- [Architecture and manifest flow](DATA_PIPELINE_ARCHITECTURE.md)
- [Hydraulic channel dictionary](HYDRAULIC_DATA_DICTIONARY.md)
- [AI4I field dictionary](AI4I_DATA_DICTIONARY.md)
- [Exploratory observations](DATA_EXPLORATION.md)
- [Preprocessing and pipeline commands](DATA_PREPROCESSING_GUIDE.md)
- [Scope and limitations](DATASET_LIMITATIONS.md)

The UCI datasets are prepared for engineering experiments subject to the split
and dataset limitations. Phase 3's visual benchmark remains data-blocked until
the publisher subset is imported and validated. No training was performed.

## Verification

The Windows pipeline completed acquisition reuse, checksum validation,
development EDA and split export for both UCI releases. Local checks
passed for 10 backend tests, 7 frontend unit tests, 2 Edge browser tests
with Axe checks and 19 data pipeline tests. Ruff, ESLint, TypeScript and
the Next.js production build passed. The pinned Matplotlib release emitted
third-party pyparsing deprecation warnings during tests.

The two UCI raw directories, including archives, occupy 633,911,952 bytes.
Git uses the existing Schannel configuration. Dataset downloads used verified
HTTPS and Git ignores runtime manifests, source bytes and derived artifacts.
Hosted checks run on the milestone 10 push and the pull request.
