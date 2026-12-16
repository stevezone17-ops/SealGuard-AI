export function workspaceError(status:number):string{
  if(status===401)return "Your session ended. Sign in again before saving.";
  if(status===403)return "You do not have permission to make this change in the selected workspace.";
  if(status===404)return "The selected record is unavailable in this workspace. Reload and choose an available asset.";
  if(status===422)return "Check the selected asset and required fields, including title, dates and completion information.";
  if(status===409)return "The record changed or conflicts with an existing record. Reload before trying again.";
  return "The workspace request could not be completed. Try again; if it persists, contact your administrator.";
}
