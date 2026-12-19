"use client";

import Link from "next/link";
import { useEffect,useState } from "react";
import { api,apiUrl } from "@/lib/api";

type Stats={open_jobs:number;total_jobs:number;total_applications:number;pending_scan:number;submitted:number;reviewing:number;shortlisted:number};
type Job={id:string;title:string;slug:string;status:string;department:string};
type App={id:string;job_title:string;full_name:string;email:string;status:string;scan_status:string};
type Page<T>={data?:{results?:T[]};results?:T[]};
const nextStatuses:Record<string,string[]>={submitted:["reviewing","rejected"],reviewing:["shortlisted","rejected"],shortlisted:["hired","rejected"],rejected:[],hired:[]};
const labels:Record<string,string>={submitted:"ثبت‌شده",reviewing:"در حال بررسی",shortlisted:"فهرست نهایی",rejected:"ردشده",hired:"استخدام‌شده"};
export default function AdminPage(){
 const [stats,setStats]=useState<Stats|null>(null);const [jobs,setJobs]=useState<Job[]>([]);const [apps,setApps]=useState<App[]>([]);const [error,setError]=useState("");const [loading,setLoading]=useState(true);
 async function load(){const [s,j,a]=await Promise.all([api<Stats>("/api/v1/careers/admin/dashboard/"),api<Page<Job>>("/api/v1/careers/admin/jobs/"),api<Page<App>>("/api/v1/careers/admin/applications/")]);setStats(s);setJobs(j.data?.results||j.results||[]);setApps(a.data?.results||a.results||[]);}
 useEffect(()=>{load().catch(e=>setError(e.message)).finally(()=>setLoading(false));},[]);
 async function updateStatus(id:string,status:string){setError("");try{await api(`/api/v1/careers/admin/applications/${id}/`,{method:"PATCH",body:JSON.stringify({status})});await load();}catch(e){setError((e as Error).message);}}
 async function updateJob(slug:string,status:string){setError("");try{await api(`/api/v1/careers/admin/jobs/${slug}/`,{method:"PATCH",body:JSON.stringify({status})});await load();}catch(e){setError((e as Error).message);}}
 return <><section className="page-head"><div className="container"><h1>پنل مدیریت</h1><p>مدیریت منابع انسانی، فرصت‌های شغلی و دسترسی کاربران</p></div></section><section className="page-content"><div className="container">
  <div style={{display:"flex",gap:10,flexWrap:"wrap",marginBottom:20}}><Link className="button button-outline" href="/admin/users">مدیریت کاربران و نقش‌ها</Link><Link className="button button-outline" href="/employer">پنل کارفرما</Link></div>
  {loading?<p className="loading">در حال دریافت اطلاعات...</p>:error?<div className="notice notice-error">{error} — این بخش فقط برای مدیر یا مسئول منابع انسانی در دسترس است.</div>:<>
   {stats&&<div className="dashboard-grid">{[["آگهی‌های باز",stats.open_jobs],["کل آگهی‌ها",stats.total_jobs],["کل درخواست‌ها",stats.total_applications],["در انتظار اسکن",stats.pending_scan],["ثبت‌شده",stats.submitted],["در حال بررسی",stats.reviewing]].map(([label,value])=><div className="stat" key={label}><span>{label}</span><strong>{value}</strong></div>)}</div>}
   <div className="panel" style={{marginBottom:22}}><h2>آگهی‌ها</h2><div className="table-wrap"><table><thead><tr><th>عنوان</th><th>واحد</th><th>وضعیت</th><th>عملیات</th></tr></thead><tbody>{jobs.map(j=><tr key={j.id}><td>{j.title}</td><td>{j.department}</td><td>{j.status}</td><td>{j.status==="draft"&&<button className="button button-primary button-small" onClick={()=>updateJob(j.slug,"published")}>انتشار</button>}</td></tr>)}</tbody></table></div></div>
   <div className="panel"><div className="section-heading"><div><h2>درخواست‌های استخدامی</h2><p>تغییر وضعیت درخواست‌ها و دریافت رزومه‌های تأییدشده</p></div><a className="button button-outline" href={apiUrl("/api/v1/careers/admin/applications/export/")}>خروجی CSV</a></div><div className="table-wrap"><table><thead><tr><th>متقاضی</th><th>شغل</th><th>ایمیل</th><th>وضعیت</th><th>تغییر وضعیت</th><th>اسکن</th><th>رزومه</th></tr></thead><tbody>{apps.map(a=><tr key={a.id}><td>{a.full_name}</td><td>{a.job_title}</td><td>{a.email}</td><td>{labels[a.status]||a.status}</td><td><select value="" disabled={(nextStatuses[a.status]||[]).length===0} onChange={e=>e.target.value&&updateStatus(a.id,e.target.value)}><option value="">انتخاب</option>{(nextStatuses[a.status]||[]).map(status=><option key={status} value={status}>{labels[status]}</option>)}</select></td><td>{a.scan_status}</td><td><a className="text-link" href={apiUrl(`/api/v1/careers/admin/applications/${a.id}/resume/`)}>دانلود</a></td></tr>)}</tbody></table></div></div>
  </>}
 </div></section></>;
}
