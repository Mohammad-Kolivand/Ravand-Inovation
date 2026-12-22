"use client";

import {FormEvent,useState} from "react";
import ProtectedPanel from "@/components/ProtectedPanel";
import {api} from "@/lib/api";

export default function AccountSecurityPage(){
  const [oldPassword,setOldPassword]=useState("");
  const [password,setPassword]=useState("");
  const [confirm,setConfirm]=useState("");
  const [message,setMessage]=useState("");
  const [error,setError]=useState(false);
  const [busy,setBusy]=useState(false);
  const checks=[
    password.length>=12,
    /[a-z]/.test(password),
    /[A-Z]/.test(password),
    /\d/.test(password),
    /[^A-Za-z0-9]/.test(password)
  ];
  const strength=checks.filter(Boolean).length;

  async function submit(event:FormEvent<HTMLFormElement>){
    event.preventDefault();
    setMessage("");
    setError(false);
    if(strength!==checks.length||password!==confirm){
      setError(true);
      setMessage("رمز جدید باید همه معیارهای امنیتی را داشته باشد و با تکرار آن یکسان باشد.");
      return;
    }
    setBusy(true);
    try{
      const result=await api<any>("/api/v1/auth/change-password/",{
        method:"POST",
        body:JSON.stringify({old_password:oldPassword,new_password:password})
      });
      setMessage(result.message||"رمز عبور با موفقیت تغییر کرد.");
      setOldPassword("");
      setPassword("");
      setConfirm("");
      if(new URLSearchParams(window.location.search).get("required")==="1"){
        window.location.replace("/login");
      }
    }catch(e){
      setError(true);
      setMessage(e instanceof Error?e.message:"تغییر رمز عبور ناموفق بود.");
    }finally{
      setBusy(false);
    }
  }

  return <ProtectedPanel allowed={[]} allowAll allowPasswordChange title="امنیت حساب">
    <h1>تغییر رمز عبور</h1>
    <p className="muted">برای حفظ امنیت حساب، رمز عبور خود را به‌روزرسانی کنید.</p>
    {typeof window!=="undefined"&&new URLSearchParams(window.location.search).get("required")==="1"&&<p className="notice notice-error">برای ورود به فضای کاری، ابتدا باید رمز اولیه خود را تغییر دهید.</p>}
    <form className="form-card" onSubmit={submit} style={{maxWidth:520}}>
      <label className="field">رمز عبور فعلی<input type="password" autoComplete="current-password" required value={oldPassword} onChange={event=>setOldPassword(event.target.value)}/></label>
      <label className="field">رمز عبور جدید<input type="password" autoComplete="new-password" required minLength={12} value={password} onChange={event=>setPassword(event.target.value)}/></label>
      <div className="password-meter" aria-live="polite">
        <div className="password-meter-head"><strong>قدرت رمز عبور</strong><span>{strength} از ۵</span></div>
        <div className="password-meter-track"><span style={{width:(strength/5*100)+"%"}}/></div>
        <ul>{["حداقل ۱۲ نویسه","حروف کوچک انگلیسی","حروف بزرگ انگلیسی","حداقل یک عدد","حداقل یک نماد"].map((label,index)=><li key={label} className={checks[index]?"valid":"invalid"}>{checks[index]?"✓":"○"} {label}</li>)}</ul>
      </div>
      <label className="field">تکرار رمز عبور جدید<input type="password" autoComplete="new-password" required minLength={12} value={confirm} onChange={event=>setConfirm(event.target.value)}/></label>
      {message&&<p className={error?"notice notice-error":"notice notice-success"}>{message}</p>}
      <button className="button button-primary" disabled={busy||strength!==5||password!==confirm}>{busy?"در حال ذخیره...":"ثبت رمز جدید"}</button>
    </form>
  </ProtectedPanel>;
}
