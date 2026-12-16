import assert from "node:assert/strict";
import {test} from "node:test";
import {renderToStaticMarkup} from "react-dom/server";
import {MaintenanceAssetSelect} from "../components/maintenance-asset-select";
import {workspaceError} from "../lib/workspace-error";

test("maintenance selection uses a labeled required native select and announces loading",()=>{
  const html=renderToStaticMarkup(<MaintenanceAssetSelect path="workspaces/example" api={async()=>({})}/>);
  assert.match(html,/<label>Maintenance asset<select name="asset_id" required=""/);
  assert.match(html,/aria-describedby="[^"]+"/);
  assert.match(html,/role="status">Loading workspace assets/);
  assert.doesNotMatch(html,/<input[^>]*name="asset_id"/);
});

test("workspace failures explain validation, access and stale selection without exposing server details",()=>{
  assert.match(workspaceError(422),/selected asset and required fields/);
  assert.match(workspaceError(403),/permission/);
  assert.match(workspaceError(404),/unavailable in this workspace/);
  assert.match(workspaceError(401),/Sign in again/);
  assert.match(workspaceError(500),/administrator/);
});
