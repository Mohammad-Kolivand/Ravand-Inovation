"use client";

import {FormEvent,useEffect,useMemo,useState} from "react";
import {api} from "@/lib/api";

type User={id:string;username:string;email:string;first_name:string;last_name:string;is_active:boolean;roles:string[]};
const roles=["Content Admin","HR Manager"];

function passwordChecks(value:string) {
  return [
    {label:"حداقل ۱۲ نویسه",valid:value.length>=12},
    {label:"حروف کوچک انگلیسی",valid:/[a-z]/.test(value)},
    {label:"حروف بزرگ انگلیسی",valid:/[A-Z]/.test(value)},
    {label:"حداقل یک عدد",valid:/\d/.test(value)},
    {label:"حداقل یک نماد (مانند ! @ #)",valid:/[^A-Za-z0-9]/.test(value)}
  ];
}

export default function UserManager() {
  const [users,setUsers]=useState<User[]>([]);
  const [error,setError]=useState("");
  const [busy,setBusy]=useState(false);
  const [password,setPassword]=useState("");
  const [confirm,setConfirm]=useState("");
  const checks=useMemo(()=>passwordChecks(password),[password]);
  const strength=checks.filter(item=>item.valid).length;

  async function load() {
    try {
      const result=await api<any>("/api/v1/auth/users/");
      setUsers(Array.isArray(result)?result:(result.data?.results||result.results||[]));
      setError("");
    } catch(e) {
      setError(e instanceof Error?e.message:"دریافت کاربران ناموفق بود.");
    }
  }

  useEffect(()=>{load();},[]);

  async function create(event:FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    if(strength!==checks.length) {
      setError("رمز عبور هنوز تمام معیارهای امنیتی را ندارد.");
      return;
    }
    if(password!==confirm) {
      setError("تکرار رمز عبور با رمز اصلی یکسان نیست.");
      return;
    }
    setBusy(true);
    const form=event.currentTarget;
    const values=new FormData(form);
    const body:Record<string,unknown>=Object.fromEntries(values.entries());
    body.roles=[String(body.roles)];
    try {
      await api("/api/v1/auth/users/",{method:"POST",body:JSON.stringify(body)});
      form.reset();
      setPassword("");
      setConfirm("");
      await load();
    } catch(e) {
      setError(e instanceof Error?e.message:"ایجاد کاربر ناموفق بود.");
    } finally {
      setBusy(false);
    }
  }

  async function update(user:User,role:string) {
    if(user.roles?.includes("Director")) return;
    try {
      await api("/api/v1/auth/users/"+user.id+"/",{method:"PATCH",body:JSON.stringify({roles:role?[role]:[]})});
      await load();
    } catch(e) {
      setError(e instanceof Error?e.message:"تغییر نقش ناموفق بود.");
    }
  }

  async function toggle(user:User) {
    if(user.roles?.includes("Director")) return;
    try {
      await api("/api/v1/auth/users/"+user.id+"/",{method:"PATCH",body:JSON.stringify({is_active:!user.is_active})});
      await load();
    } catch(e) {
      setError(e instanceof Error?e.message:"تغییر وضعیت ناموفق بود.");
    }
  }

  return <div className="manager-layout">
    <form className="form-card" onSubmit={create}>
      <h2>ایجاد کاربر سازمانی</h2>
      <p>برای هر حساب فقط یک نقش سازمانی قابل انتخاب است.</p>
      <label className="field">نام کاربری<input name="username" required minLength={3}/></label>
      <label className="field">ایمیل<input name="email" type="email" required/></label>
      <label className="field">نام<input name="first_name"/></label>
      <label className="field">نام خانوادگی<input name="last_name"/></label>
      <label className="field">رمز عبور اولیه<input name="password" type="password" required minLength={12} autoComplete="new-password" value={password} onChange={event=>setPassword(event.target.value)}/></label>
      <div className="password-meter" aria-live="polite">
        <div className="password-meter-head"><strong>قدرت رمز عبور</strong><span>{password?strength+" از "+checks.length:"وارد نشده"}</span></div>
        <div className="password-meter-track"><span style={{width:(strength/checks.length*100)+"%"}}/></div>
        <ul>{checks.map(item=><li key={item.label} className={item.valid?"valid":"invalid"}>{item.valid?"✓":"○"} {item.label}</li>)}</ul>
      </div>
      <label className="field">تکرار رمز عبور<input name="password_confirm" type="password" required minLength={12} autoComplete="new-password" value={confirm} onChange={event=>setConfirm(event.target.value)}/></label>
      {confirm&&<p className={password===confirm?"password-match":"password-mismatch"}>{password===confirm?"تکرار رمز عبور مطابقت دارد.":"رمزهای عبور یکسان نیستند."}</p>}
      <label className="field">نقش سازمانی<select name="roles" required><option value="Content Admin">ادمین محتوا</option><option value="HR Manager">منابع انسانی</option></select></label>
      <button className="button button-primary" disabled={busy||strength!==checks.length||password!==confirm}>{busy?"در حال ایجاد...":"ایجاد کاربر"}</button>
      {error&&<p className="notice notice-error">{error}</p>}
    </form>
    <section className="panel">
      <h2>کاربران ثبت‌شده</h2>
      {error&&<p className="notice notice-error">{error}</p>}
      <div className="table-wrap"><table><thead><tr><th>کاربر</th><th>ایمیل</th><th>نقش</th><th>وضعیت</th><th>عملیات</th></tr></thead>
        <tbody>{users.map(user=>{
          const isDirector=user.roles?.includes("Director");
          return <tr key={user.id}>
            <td>{user.first_name} {user.last_name} ({user.username})</td>
            <td>{user.email}</td>
            <td>{isDirector?<strong>مدیر کل</strong>:<select value={user.roles?.[0]||""} onChange={event=>update(user,event.target.value)}><option value="">کاربر عادی</option>{roles.map(role=><option key={role} value={role}>{role}</option>)}</select>}</td>
            <td>{user.is_active?"فعال":"غیرفعال"}</td>
            <td><button className="button button-outline button-small" disabled={isDirector} onClick={()=>toggle(user)}>{user.is_active?"غیرفعال‌سازی":"فعال‌سازی"}</button></td>
          </tr>;
        })}</tbody>
      </table></div>
    </section>
  </div>;
}
