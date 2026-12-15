# workspace ui architecture

Workspace changes remount the overview and records view, clearing local data. The overview cancels state publication on unmount. Authorization remains server-side through the workspace API. Research-mode live streams are never opened from the database console.
