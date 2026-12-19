"use client";

import Link from "next/link";
import { useEffect,useState } from "react";
import { useSearchParams } from "next/navigation";
import { api } from "@/lib/api";

export default function VerifyEmailPage(){
  const params=useSearchParams();const [message,setMessage]=useState("در حال بررسی لینک تأیید...");const [error,setError]=useState(false);
  useEffect(()=>{const uid=params.get("uid"),token=params.get("token");if(!uid||!token){setMessage("لینک تأیید کامل نیست.");setError(true);return;}api("/api/v1/auth/email/verify/",{method:"POST",body:JSON.stringify({uid,token})}).then((r:any)=>setMessage(r.message||"ایمیل شما تأیید شد.")).catch((e:Error)=>{setMessage(e.message);setError(true);});},[params]);
  return <div className="form-shell"><div className="form-card"><h1>تأیید ایمیل</h1><div className={error?"notice notice-error":"notice notice-success"}>{message}</div><Link className="button button-primary form-submit" href="/login">رفتن به صفحه ورود</Link></div></div>;
}
