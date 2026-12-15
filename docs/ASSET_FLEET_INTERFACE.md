# Asset fleet interface

Search matches the name and external identifier within the bounded API response. Sorting supports both fields. Pagination displays ten records per page and clamps after filtering. The identifier column can be hidden. Each row opens existing sensor configuration, twin snapshot and sensor history actions. Health remains Snapshot required until actual snapshot records are queried. The UI never substitutes a synthetic health score.

Permissions remain enforced by the backend. Creation controls are available to owner, admin and engineer roles. Historical records are read through the selected workspace and asset identifiers.
