"use client";

import Link from "next/link";
import { useEffect,useState } from "react";
import { api } from "@/lib/api";

type Application={id:string;job:string;status:string;scan_status:string;submitted_at:string};
type Profile={username:string;email:string;first_name:string;last_name:string};
type ListResponse={data?:{results?:Application[]};results?:Application[]};
export default function CandidateDashboard(){
 const [profile,setProfile]=useState<Profile|null>(null);const [items,setItems]=useState<Application[]>([]);const [error,setError]=useState("");const [loading,setLoading]=useState(true);
 useEffect(()=>{Promise.all([api<Profile>("/api/v1/auth/profile/"),api<ListResponse>("/api/v1/careers/my-applications/")]).then(([p,a])=>{setProfile(p);setItems(a.data?.results||a.results||[]);}).catch(e=>setError(e.message)).finally(()=>setLoading(false));},[]);
 async function logout(){try{await api("/api/v1/auth/logout/",{method:"POST",body:JSON.stringify({})});window.location.href="/";}catch(e){setError((e as Error).message);}}
 return <><section className="page-head"><div className="container"><h1>پنل کارجو</h1><p>اطلاعات حساب و وضعیت درخواست‌های استخدامی شما</p></div></section><section className="page-content"><div className="container">{loading?<p className="loading">در حال بارگذاری پنل...</p>:error?<div className="notice notice-error">{error} — <Link href="/login">ورود مجدد</Link></div>:<><div className="panel" style={{marginBottom:20,display:"flex",justifyContent:"space-between",alignItems:"center",gap:12}}><div><h2>{profile?.first_name||profile?.username||"کاربر"} عزیز، خوش آمدید</h2><p>{profile?.email}</p></div><button className="button button-outline" onClick={logout}>خروج</button></div><div className="section-heading"><div><h2>درخواست‌های من</h2><p>آخرین وضعیت درخواست‌های ارسال‌شده</p></div><Link href="/jobs" className="button button-primary">مشاهده فرصت‌ها</Link></div>{items.length===0?<div className="empty-state">هنوز درخواستی ثبت نکرده‌اید.</div>:<div className="panel table-wrap"><table><thead><tr><th>عنوان شغل</th><th>وضعیت</th><th>بررسی فایل</th><th>تاریخ ثبت</th></tr></thead><tbody>{items.map(a=><tr key={a.id}><td>{a.job}</td><td>{a.status}</td><td>{a.scan_status}</td><td>{new Date(a.submitted_at).toLocaleDateString("fa-IR")}</td></tr>)}</tbody></table></div>}</>}</div></section></>;
}
