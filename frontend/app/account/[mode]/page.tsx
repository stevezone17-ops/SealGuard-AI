import { notFound } from "next/navigation";
import { AccountForm } from "../../../components/account-form";
import { AuthBrand } from "../../../components/auth-brand";
import "./../../auth.css";

export default async function Account({params}: {params:Promise<{mode:string}>}) {
  const {mode} = await params;
  if (mode !== "login" && mode !== "register") notFound();
  return <><a href="#main-content" className="skip-link">Skip to content</a><div className="auth-layout"><AuthBrand/><main id="main-content" className="auth-main" tabIndex={-1}><AccountForm key={mode} register={mode === "register"}/></main></div></>;
}
