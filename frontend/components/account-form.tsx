"use client";

import Link from "next/link";
import {useRouter} from "next/navigation";
import {useState, useSyncExternalStore, type FormEvent} from "react";

const subscribe = () => () => {};

export function AccountForm({register}: {register:boolean}) {
  const router = useRouter();
  const [message,setMessage] = useState("");
  const [busy,setBusy] = useState(false);
  const hydrated = useSyncExternalStore(subscribe, () => true, () => false);
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    const data = Object.fromEntries(new FormData(event.currentTarget));
    try {
      const response = await fetch("/api/application/auth/" + (register ? "register" : "login"), {
        method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data),
      });
      if (!response.ok) {
        setMessage(response.status === 429 ? "Too many attempts. Try again in a minute." :
          "The account request could not be completed.");
        return;
      }
      router.push(register ? "/account/login" : "/dashboard");
      router.refresh();
    } catch { setMessage("The backend is unavailable."); }
    finally { setBusy(false); }
  }
  return <section className="panel iot-pane">
    <h1>{register ? "Create account" : "Sign in"}</h1>
    <form className="account-fields" onSubmit={submit}>
      <label>Email<input type="email" name="email" autoComplete="email" required maxLength={254} disabled={!hydrated}/></label>
      <label>Password<input type="password" name="password" autoComplete={register ? "new-password" : "current-password"}
        required minLength={12} maxLength={128} disabled={!hydrated}/></label>
      <button disabled={!hydrated || busy}>{register ? "Create account" : "Sign in"}</button>
    </form>
    <p role="status">{message}</p>
    <Link href={register ? "/account/login" : "/account/register"}>
      {register ? "Sign in to an existing account" : "Create an account"}</Link>
  </section>;
}
