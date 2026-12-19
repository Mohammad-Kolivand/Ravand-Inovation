"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { api } from "@/lib/api";

export default function RegisterPage(){
  const [username,setUsername]=useState("");
  const [email,setEmail]=useState("");
  const [password,setPassword]=useState("");
  const [confirm,setConfirm]=useState("");
  const [error,setError]=useState("");
  const [success,setSuccess]=useState("");
  const [busy,setBusy]=useState(false);
  const [resending,setResending]=useState(false);
  const [resendMessage,setResendMessage]=useState("");
  async function submit(event:FormEvent<HTMLFormElement>){
    event.preventDefault();setError("");setSuccess("");setBusy(true);
    try{
      const result=await api<{message:string}>("/api/v1/auth/register/",{
        method:"POST",
        body:JSON.stringify({username,email,password,password_confirm:confirm})
      });
      setSuccess(result.message||"حساب ساخته شد. ایمیل خود را برای تأیید بررسی کنید.");
    }catch(err){setError((err as Error).message);}finally{setBusy(false);}
  }
  async function resend(){
    setResending(true);setResendMessage("");setError("");
    try{
      const result=await api<{message:string}>("/api/v1/auth/email/resend-verification/",{
        method:"POST",body:JSON.stringify({email})
      });
      setResendMessage(result.message||"در صورت نیاز، ایمیل تأیید ارسال می‌شود.");
    }catch(err){setError((err as Error).message);}finally{setResending(false);}
  }
  return <div className="form-shell"><form className="form-card" onSubmit={submit}>
    <h1>ایجاد حساب کاربری</h1>
    <p>ثبت‌نام با ایمیل انجام می‌شود و برای ورود باید ایمیل خود را تأیید کنید.</p>
    {error&&<div className="notice notice-error">{error}</div>}
    {success&&<div className="notice notice-success">{success}</div>}
    <div className="field"><label>نام کاربری</label><input required minLength={3} value={username} onChange={e=>setUsername(e.target.value)} /></div>
    <div className="field"><label>ایمیل</label><input type="email" required autoComplete="email" value={email} onChange={e=>setEmail(e.target.value)} /></div>
    <div className="field"><label>رمز عبور</label><input type="password" required minLength={10} autoComplete="new-password" value={password} onChange={e=>setPassword(e.target.value)} /></div>
    <div className="field"><label>تکرار رمز عبور</label><input type="password" required minLength={10} autoComplete="new-password" value={confirm} onChange={e=>setConfirm(e.target.value)} /></div>
    <button className="button button-primary form-submit" disabled={busy}>{busy?"در حال ثبت‌نام...":"ساخت حساب"}</button>
    {success&&<div className="form-foot"><button type="button" className="text-link" onClick={resend} disabled={resending}>{resending?"در حال ارسال...":"ارسال مجدد ایمیل تأیید"}</button>{resendMessage&&<div className="notice notice-success">{resendMessage}</div>}</div>}
    <div className="form-foot">قبلاً ثبت‌نام کرده‌اید؟ <Link href="/login">وارد شوید</Link></div>
  </form></div>;
}
