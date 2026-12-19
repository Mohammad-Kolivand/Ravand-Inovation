"use client";

import { useEffect,useState } from "react";
import { api,apiUrl } from "@/lib/api";

type Stats={open_jobs:number;total_jobs:number;total_applications:number;pending_scan:number;submitted:number;reviewing:number;shortlisted:number};
type Job={id:string;title:string;slug:string;status:string;department:string};
type App={id:string;job_title:string;full_name:string;email:string;status:string;scan_status:string};
type Page<T>={data?:{results?:T[]};results?:T[]};
export default function AdminPage(){
 const [stats,setStats]=useState<Stats|null>(null);const [jobs,setJobs]=useState<Job[]>([]);const [apps,setApps]=useState<App[]>([]);const [error,setError]=useState("");const [loading,setLoading]=useState(true);
 useEffect(()=>{Promise.all([api<Stats>("/api/v1/careers/admin/dashboard/"),api<Page<Job>>("/api/v1/careers/admin/jobs/"),api<Page<App>>("/api/v1/careers/admin/applications/")]).then(([s,j,a])=>{setStats(s);setJobs(j.data?.results||j.results||[]);setApps(a.data?.results||a.results||[]);}).catch(e=>setError(e.message)).finally(()=>setLoading(false));},[]);
 return <><section className="page-head"><div className="container"><h1>مدیریت منابع انسانی</h1><p>نمای کلی آگهی‌ها و درخواست‌های استخدامی</p></div></section><section className="page-content"><div className="container">{loading?<p className="loading">در حال دریافت اطلاعات...</p>:error?<div className="notice notice-error">{error} — این بخش فقط برای مدیر یا مسئول منابع انسانی در دسترس است.</div>:<>{stats&&<div className="dashboard-grid">{[["آگهی‌های باز",stats.open_jobs],["کل آگهی‌ها",stats.total_jobs],["کل درخواست‌ها",stats.total_applications],["در انتظار اسکن",stats.pending_scan],["ثبت‌شده",stats.submitted],["در حال بررسی",stats.reviewing]].map(([label,value])=><div className="stat" key={label}><span>{label}</span><strong>{value}</strong></div>)}</div>}<div className="panel" style={{marginBottom:22}}><h2>آگهی‌ها</h2><div className="table-wrap"><table><thead><tr><th>عنوان</th><th>واحد</th><th>وضعیت</th></tr></thead><tbody>{jobs.map(j=><tr key={j.id}><td>{j.title}</td><td>{j.department}</td><td>{j.status}</td></tr>)}</tbody></table></div></div><div className="panel"><div className="section-heading"><div><h2>درخواست‌های استخدامی</h2></div><a className="button button-outline" href={apiUrl("/api/v1/careers/admin/applications/export/")}>خروجی CSV</a></div><div className="table-wrap"><table><thead><tr><th>متقاضی</th><th>شغل</th><th>ایمیل</th><th>وضعیت</th><th>اسکن</th></tr></thead><tbody>{apps.map(a=><tr key={a.id}><td>{a.full_name}</td><td>{a.job_title}</td><td>{a.email}</td><td>{a.status}</td><td>{a.scan_status}</td></tr>)}</tbody></table></div></div></>}</div></section></>;
}
