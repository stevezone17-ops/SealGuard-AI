import { notFound } from "next/navigation";
import { AccountForm } from "../../../components/account-form";
import { Navigation } from "../../../components/navigation";

export default async function Account({params}: {params:Promise<{mode:string}>}) {
  const {mode} = await params;
  if (mode !== "login" && mode !== "register") notFound();
  return <><Navigation/><main id="main-content" className="shell"><AccountForm register={mode === "register"}/></main></>;
}
