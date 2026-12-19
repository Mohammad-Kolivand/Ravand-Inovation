"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";

function getWorkspace(roles:string[]) {
  if (roles.includes("Director")) return "/director";
  if (roles.includes("Content Admin")) return "/admin";
  if (roles.includes("HR Manager")) return "/hr";
  return "/dashboard";
}

export default function LoginPage() {
  const router=useRouter();
  const [username,setUsername]=useState("");
  const [password,setPassword]=useState("");
  const [error,setError]=useState("");
  const [busy,setBusy]=useState(false);

  async function submit(event:FormEvent<HTMLFormElement>){
    event.preventDefault();
    setError("");
    setBusy(true);
    try {
      await api("/api/v1/auth/login/",{method:"POST",body:JSON.stringify({username,password})});
      const user=await api<{roles:string[];must_change_password?:boolean}>("/api/v1/auth/profile/");
      router.replace(user.must_change_password?"/account/security?required=1":getWorkspace(user.roles||[]));
    } catch(err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return <div className="form-shell">
    <form className="form-card" onSubmit={submit}>
      <h1>ورود به حساب</h1>
      <p>برای ادامه، اطلاعات حساب خود را وارد کنید.</p>
      {error&&<div className="notice notice-error">{error}</div>}
      <div className="field"><label>نام کاربری یا ایمیل</label><input autoComplete="username" required value={username} onChange={e=>setUsername(e.target.value)} /></div>
      <div className="field"><label>رمز عبور</label><input type="password" autoComplete="current-password" required value={password} onChange={e=>setPassword(e.target.value)} /></div>
      <button className="button button-primary form-submit" disabled={busy}>{busy?"در حال ورود...":"ورود"}</button>
      <div className="form-foot"><Link href="/forgot-password">رمز عبور را فراموش کرده‌اید؟</Link><br/>حساب ندارید؟ <Link href="/register">ثبت‌نام کنید</Link></div>
    </form>
  </div>;
}
