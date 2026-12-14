# Digital twin design

```mermaid
flowchart LR
  Scenario --> Generator
  Generator --> Measurements --> Twin --> State
  Scenario --> Truth[Experimental labels]
  State --> Evaluation
  Truth --> Evaluation
```

Hidden fault labels feed experimental evaluation only. State inference uses validated measurements and freshness. The hierarchy models a research scenario without calibration to physical equipment.
