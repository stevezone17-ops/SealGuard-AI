# Machine learning architecture

Phase 3 consumes the Phase 2 source manifests, split assignments and feature
contracts. Development training and evaluation use named experiments. Model
and metric reports live under the configured data root, outside Git.

```mermaid
flowchart LR
    Source[Verified Phase 2 source] --> Split[Immutable split manifest]
    Split --> Dev[Training and validation]
    Dev --> Freeze[Model and threshold freeze]
    Split --> Test[Held-out test]
    Test --> Audit[Final evaluation]
    Freeze --> Audit
    Freeze --> Registry[Local registry]
    Registry --> API[Prediction API]
```

The existing API and dashboard remain independent of raw data acquisition.
