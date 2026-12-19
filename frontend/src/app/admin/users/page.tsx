"use client";

import Link from "next/link";
import { FormEvent,useEffect,useState } from "react";
import { api } from "@/lib/api";

type User={id:string;username:string;email:string;email_verified:boolean;is_active:boolean;roles:string[];must_change_password:boolean};
type Page={data?:{results?:User[]};results?:User[]};
const roles=["Administrator","Content Manager","Product Manager","HR Manager","Employer","Support Manager","SEO Manager"];
export default function AdminUsersPage(){
 const [users,setUsers]=useState<User[]>([]);
 const [username,setUsername]=useState("");const [email,setEmail]=useState("");const [password,setPassword]=useState("");const [confirm,setConfirm]=useState("");const [selected,setSelected]=useState<string[]>([]);
 const [error,setError]=useState("");const [message,setMessage]=useState("");const [busy,setBusy]=useState(false);
 async function load(){const result=await api<Page>("/api/v1/auth/users/");setUsers(result.data?.results||result.results||[]);}
 useEffect(()=>{load().catch(e=>setError(e.message));},[]);
 function toggleRole(role:string){setSelected(current=>current.includes(role)?current.filter(x=>x!==role):[...current,role]);}
 async function createUser(e:FormEvent){e.preventDefault();setBusy(true);setError("");setMessage("");try{await api("/api/v1/auth/users/",{method:"POST",body:JSON.stringify({username,email,password,password_confirm:confirm,roles:selected,is_active:true})});setUsername("");setEmail("");setPassword("");setConfirm("");setSelected([]);setMessage("کاربر ساخته شد. لینک تأیید ایمیل برای او ارسال شده است.");await load();}catch(e){setError((e as Error).message);}finally{setBusy(false);}}
 async function updateUser(user:User,patch:Record<string,unknown>){setError("");try{await api(`/api/v1/auth/users/${user.id}/`,{method:"PATCH",body:JSON.stringify(patch)});await load();}catch(e){setError((e as Error).message);}}
 async function resendVerification(user:User){setError("");setMessage("");try{const result=await api<{message:string}>("/api/v1/auth/email/resend-verification/",{method:"POST",body:JSON.stringify({email:user.email})});setMessage(result.message);}catch(e){setError((e as Error).message);}}
 return <><section className="page-head"><div className="container"><h1>مدیریت کاربران</h1><p>ایجاد حساب، تخصیص نقش و مدیریت دسترسی‌ها</p></div></section><section className="page-content"><div className="container"><Link className="text-link" href="/admin">← بازگشت به پنل مدیریت</Link>{error&&<div className="notice notice-error">{error}</div>}{message&&<div className="notice notice-success">{message}</div>}
 <div className="panel" style={{margin:"20px 0"}}><h2>ایجاد کاربر جدید</h2><form onSubmit={createUser}><div className="field"><label>نام کاربری</label><input required value={username} onChange={e=>setUsername(e.target.value)} /></div><div className="field"><label>ایمیل</label><input type="email" required value={email} onChange={e=>setEmail(e.target.value)} /></div><div className="field"><label>رمز اولیه</label><input type="password" minLength={10} required value={password} onChange={e=>setPassword(e.target.value)} /></div><div className="field"><label>تکرار رمز</label><input type="password" minLength={10} required value={confirm} onChange={e=>setConfirm(e.target.value)} /></div><div className="field"><label>نقش‌ها</label><div style={{display:"flex",gap:14,flexWrap:"wrap"}}>{roles.map(role=><label key={role} style={{display:"flex",gap:6,alignItems:"center"}}><input type="checkbox" checked={selected.includes(role)} onChange={()=>toggleRole(role)} />{role}</label>)}</div></div><button className="button button-primary" disabled={busy}>{busy?"در حال ایجاد...":"ایجاد کاربر"}</button></form></div>
 <div className="panel"><h2>فهرست کاربران</h2><div className="table-wrap"><table><thead><tr><th>نام کاربری</th><th>ایمیل</th><th>تأیید ایمیل</th><th>نقش‌ها</th><th>وضعیت</th><th>عملیات</th></tr></thead><tbody>{users.map(user=><tr key={user.id}><td>{user.username}</td><td>{user.email}</td><td>{user.email_verified?"تأییدشده":"در انتظار"}</td><td><select value={user.roles[0]||""} onChange={e=>updateUser(user,{roles:e.target.value?[e.target.value]:[]})}><option value="">بدون نقش</option>{roles.map(role=><option key={role} value={role}>{role}</option>)}</select></td><td>{user.is_active?"فعال":"غیرفعال"}</td><td><button className="button button-outline button-small" onClick={()=>updateUser(user,{is_active:!user.is_active})}>{user.is_active?"غیرفعال‌سازی":"فعال‌سازی"}</button>{!user.email_verified&&<button className="button button-outline button-small" onClick={()=>resendVerification(user)}>ارسال تأیید ایمیل</button>}</td></tr>)}</tbody></table></div></div>
 </div></section></>;
}
