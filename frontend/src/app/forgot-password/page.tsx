"use client";

import Link from "next/link";
import { FormEvent,useState } from "react";
import { api } from "@/lib/api";

export default function ForgotPasswordPage(){
 const [email,setEmail]=useState("");const [message,setMessage]=useState("");const [error,setError]=useState("");const [busy,setBusy]=useState(false);
 async function submit(e:FormEvent){e.preventDefault();setBusy(true);setError("");setMessage("");try{const r=await api<{message:string}>("/api/v1/auth/password/reset/",{method:"POST",body:JSON.stringify({email})});setMessage(r.message);}catch(err){setError((err as Error).message);}finally{setBusy(false);}}
 return <div className="form-shell"><form className="form-card" onSubmit={submit}><h1>بازیابی رمز عبور</h1><p>ایمیل حساب خود را وارد کنید تا در صورت وجود حساب واجد شرایط، لینک بازیابی ارسال شود.</p>{error&&<div className="notice notice-error">{error}</div>}{message&&<div className="notice notice-success">{message}</div>}<div className="field"><label>ایمیل</label><input type="email" required value={email} onChange={e=>setEmail(e.target.value)} /></div><button className="button button-primary form-submit" disabled={busy}>{busy?"در حال ارسال...":"ارسال لینک بازیابی"}</button><div className="form-foot"><Link href="/login">بازگشت به ورود</Link></div></form></div>;
}
