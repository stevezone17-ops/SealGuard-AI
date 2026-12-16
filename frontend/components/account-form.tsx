"use client";
import Link from "next/link";
import {useRouter} from "next/navigation";
import {useState,useSyncExternalStore,type FormEvent} from "react";
const subscribe=()=>()=>{};
export function AccountForm({register}:{register:boolean}){
 const router=useRouter();const [message,setMessage]=useState("");const [busy,setBusy]=useState(false);const [visible,setVisible]=useState(false);const [password,setPassword]=useState("");const [confirmation,setConfirmation]=useState("");
 const hydrated=useSyncExternalStore(subscribe,()=>true,()=>false);
 async function submit(event:FormEvent<HTMLFormElement>){event.preventDefault();setMessage("");const form=event.currentTarget; if(register&&password!==confirmation){setMessage("Passwords do not match. Confirm the same password in both fields.");form.querySelector<HTMLInputElement>('[name="confirmation"]')?.focus();return;}setBusy(true);const data=Object.fromEntries(new FormData(event.currentTarget));delete data.confirmation;
 try{const response=await fetch("/api/application/auth/"+(register?"register":"login"),{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)});
 if(!response.ok){setMessage(response.status===429?"Too many attempts. Try again in a minute.":response.status===401?"Email or password is incorrect. Check your details and try again.":"The account request could not be completed. Check your details and try again.");return;}
 router.push(register?"/account/login":"/dashboard");router.refresh();}catch{setMessage("The backend is unavailable. Please try again.");}finally{setBusy(false);}}
 return <section className="auth-card"><p className="auth-kicker">{register?"ACCOUNT REGISTRATION":"WORKSPACE ACCESS"}</p><h1>{register?"Create your engineering workspace":"Welcome back"}</h1><p className="auth-description">{register?"Create an account, then sign in to set up your first workspace.":"Sign in to your engineering workspace."}</p>
 <form className="auth-form" onSubmit={submit} aria-busy={busy}>
 <label>Email<input type="email" name="email" autoComplete="email" required maxLength={254} disabled={!hydrated}/></label>
 <label>Password<span className="auth-password"><input aria-label="Password" type={visible?"text":"password"} name="password" value={password} onChange={event=>setPassword(event.target.value)} aria-describedby={register?"password-requirements":undefined} autoComplete={register?"new-password":"current-password"} required minLength={12} maxLength={128} disabled={!hydrated}/><button type="button" aria-label={visible?"Hide password":"Show password"} aria-pressed={visible} onClick={()=>setVisible(!visible)}>{visible?"Hide":"Show"}</button></span></label>
 {register&&<><ul id="password-requirements" className="auth-requirements"><li>{password.length>=12?"Met":"Required"}: at least 12 characters</li><li>{password.length<=128?"Met":"Required"}: no more than 128 characters</li></ul><label>Confirm password<input name="confirmation" type={visible?"text":"password"} value={confirmation} onChange={event=>setConfirmation(event.target.value)} autoComplete="new-password" minLength={12} maxLength={128} required aria-describedby="confirmation-help"/></label><p id="confirmation-help" className="auth-requirements">Enter the same password again. The visibility control applies to both password fields.</p></>}
 <button className="auth-submit" disabled={!hydrated||busy}>{busy&&<span className="auth-spinner" aria-hidden="true"/>}{busy?"Please wait…":register?"Create account":"Sign in"}</button></form>
 <p className="auth-message" role="status">{message}</p><p className="auth-switch"><Link href={register?"/account/login":"/account/register"}>{register?"Sign in to an existing account":"Create an account"}</Link></p><Link className="auth-home" href="/">Back to homepage</Link></section>;
}
