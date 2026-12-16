"use client";
import Link from "next/link";
import {useRouter} from "next/navigation";
import {useState,useSyncExternalStore,type FormEvent} from "react";
const subscribe=()=>()=>{};
export function AccountForm({register}:{register:boolean}){
 const router=useRouter();const [message,setMessage]=useState("");const [busy,setBusy]=useState(false);const [visible,setVisible]=useState(false);
 const hydrated=useSyncExternalStore(subscribe,()=>true,()=>false);
 async function submit(event:FormEvent<HTMLFormElement>){event.preventDefault();setMessage("");setBusy(true);const data=Object.fromEntries(new FormData(event.currentTarget));
 try{const response=await fetch("/api/application/auth/"+(register?"register":"login"),{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)});
 if(!response.ok){setMessage(response.status===429?"Too many attempts. Try again in a minute.":response.status===401?"Email or password is incorrect. Check your details and try again.":"The account request could not be completed. Check your details and try again.");return;}
 router.push(register?"/account/login":"/dashboard");router.refresh();}catch{setMessage("The backend is unavailable. Please try again.");}finally{setBusy(false);}}
 return <section className="auth-card"><p className="auth-kicker">{register?"ACCOUNT REGISTRATION":"WORKSPACE ACCESS"}</p><h1>{register?"Create account":"Welcome back"}</h1><p className="auth-description">{register?"Register to get started.":"Sign in to your engineering workspace."}</p>
 <form className="auth-form" onSubmit={submit} aria-busy={busy}>
 <label>Email<input type="email" name="email" autoComplete="email" required maxLength={254} disabled={!hydrated}/></label>
 <label>Password<span className="auth-password"><input type={visible?"text":"password"} name="password" autoComplete={register?"new-password":"current-password"} required minLength={12} maxLength={128} disabled={!hydrated}/><button type="button" aria-label={visible?"Hide password":"Show password"} aria-pressed={visible} onClick={()=>setVisible(!visible)}>{visible?"Hide":"Show"}</button></span></label>
 <button className="auth-submit" disabled={!hydrated||busy}>{busy&&<span className="auth-spinner" aria-hidden="true"/>}{busy?"Please wait…":register?"Create account":"Sign in"}</button></form>
 <p className="auth-message" role="status">{message}</p><p className="auth-switch"><Link href={register?"/account/login":"/account/register"}>{register?"Sign in to an existing account":"Create an account"}</Link></p><Link className="auth-home" href="/">Back to homepage</Link></section>;
}
