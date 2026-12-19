"use client";

import Link from "next/link";
import { useEffect,useState } from "react";
import { api } from "@/lib/api";

export default function VerifyEmailPage(){
  const [message,setMessage]=useState("در حال بررسی لینک تأیید...");
  const [error,setError]=useState(false);
  useEffect(()=>{
    const params=new URLSearchParams(window.location.search);
    const uid=params.get("uid"),token=params.get("token");
    if(!uid||!token){setMessage("لینک تأیید کامل نیست.");setError(true);return;}
    api("/api/v1/auth/email/verify/",{method:"POST",body:JSON.stringify({uid,token})})
      .then((result:any)=>setMessage(result.message||"ایمیل شما تأیید شد."))
      .catch((err:Error)=>{setMessage(err.message);setError(true);});
  },[]);
  return <div className="form-shell"><div className="form-card"><h1>تأیید ایمیل</h1><div className={error?"notice notice-error":"notice notice-success"}>{message}</div><Link className="button button-primary form-submit" href="/login">رفتن به صفحه ورود</Link></div></div>;
}
