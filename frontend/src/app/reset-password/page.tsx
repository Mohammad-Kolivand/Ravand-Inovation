"use client";

import Link from "next/link";
import { FormEvent,useState } from "react";
import { useSearchParams } from "next/navigation";
import { api } from "@/lib/api";

export default function ResetPasswordPage(){
 const params=useSearchParams();const [password,setPassword]=useState("");const [confirm,setConfirm]=useState("");const [message,setMessage]=useState("");const [error,setError]=useState("");const [busy,setBusy]=useState(false);
 async function submit(e:FormEvent){e.preventDefault();setError("");setMessage("");if(password!==confirm){setError("تکرار رمز عبور مطابقت ندارد.");return;}const uid=params.get("uid"),token=params.get("token");if(!uid||!token){setError("لینک بازیابی معتبر نیست.");return;}setBusy(true);try{const r=await api<{message:string}>("/api/v1/auth/password/reset/confirm/",{method:"POST",body:JSON.stringify({uid,token,new_password:password})});setMessage(r.message);}catch(err){setError((err as Error).message);}finally{setBusy(false);}}
 return <div className="form-shell"><form className="form-card" onSubmit={submit}><h1>تنظیم رمز جدید</h1><p>رمز جدید باید حداقل ۱۰ کاراکتر داشته باشد.</p>{error&&<div className="notice notice-error">{error}</div>}{message&&<div className="notice notice-success">{message}</div>}<div className="field"><label>رمز عبور جدید</label><input type="password" required minLength={10} value={password} onChange={e=>setPassword(e.target.value)} /></div><div className="field"><label>تکرار رمز عبور</label><input type="password" required minLength={10} value={confirm} onChange={e=>setConfirm(e.target.value)} /></div><button className="button button-primary form-submit" disabled={busy}>{busy?"در حال ذخیره...":"ثبت رمز جدید"}</button><div className="form-foot"><Link href="/login">بازگشت به ورود</Link></div></form></div>;
}
