"use client";
import {workspaceError} from "./workspace-error";
import {useCallback} from "react";
import {useRouter} from "next/navigation";
import type {Api} from "../components/workspace-records";
export function useApplicationRequest():Api{
 const router=useRouter();
 return useCallback(async(path,method="GET",body)=>{
  const response=await fetch("/api/application/"+path,{method,cache:"no-store",
    headers:body?{"Content-Type":"application/json"}:{},body:body?JSON.stringify(body):undefined});
  if(response.status===401)router.replace("/account/login");
  if(!response.ok)throw Error(workspaceError(response.status));
  return response.json();
 },[router]);
}
