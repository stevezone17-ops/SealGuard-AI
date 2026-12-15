# Digital twin interface

A responsive SVG shows reservoir, electric motor coupling, pump, control valve, actuator, cooler, accumulator and simulated seal. Keyboard buttons select components; a separate detail panel shows associated readings, timestamps, missing sensor associations and recorded asset alerts. Solid hydraulic lines and dashed motor coupling are identified. The topology is conceptual, with simplified symbols and illustrative flow; no physical solver or pressure relief model is claimed.

Research state comes from the existing twin snapshot and remains asset-level. The interface does not attribute asset faults to the selected component. Offline and insufficient-data states remain distinct from normal operation. Local session controls form a bounded 50-event timeline, explicitly separated from persisted alert history.
