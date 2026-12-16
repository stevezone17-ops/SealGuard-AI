# Dashboard metric definitions

The executive overview uses /fleet/summary PostgreSQL aggregates across the complete authorized workspace. Registered assets count every asset; recorded alerts and work orders count all stored states, with state breakdowns. Prediction and visual inspection totals count workspace history rows. Jobs count only the current actor’s workspace jobs. Successful mutations refresh the overview; failed requests display Unavailable.

Recorded asset conditions use the latest persisted snapshot, defaulting to insufficient_data if absent. Sensor freshness counts configured sensors by last stored event timestamp: recent, delayed and never_seen. The response reports its observation time and silence window. Freshness does not assert connectivity or valid measurements. These totals are independent of fleet page/search filters; fleet’s matching total is a separate server-side count.

Related history lists and exports remain bounded and explicitly labeled. No uptime, savings, physical validation or inferred fault probability is fabricated. See FLEET_AGGREGATION_VERIFICATION.md for actual synthetic verification and query measurements.
