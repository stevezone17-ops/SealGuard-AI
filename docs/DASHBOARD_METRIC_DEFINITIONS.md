# Dashboard metric definitions

| Metric | Endpoint | Meaning |
|---|---|---|
| Registered assets | assets | Records in returned assets page |
| Recorded alerts | alerts | Records in returned alerts page, all returned states |
| Work orders | work-orders | Records in returned orders page |
| Predictions | history/predictions | Returned prediction history items |
| Visual inspections | history/inspections | Returned inspection history items |
| My jobs | jobs | Returned jobs visible to current principal |

All requests are workspace scoped. Counts are bounded and explicitly labeled. Empty successful responses show zero; failed requests show Unavailable. Counts refresh after successful mutations and on workspace changes. They do not represent continuous live subscriptions.
