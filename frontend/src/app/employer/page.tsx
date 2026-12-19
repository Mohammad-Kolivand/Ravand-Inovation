"use client";

import Link from "next/link";
import { FormEvent,useEffect,useState } from "react";
import { api, apiUrl } from "@/lib/api";

type Job={id:string;title:string;slug:string;status:string;department:string};
type Application={id:string;job_title:string;full_name:string;email:string;status:string;scan_status:string};
type Page<T>={data?:{results?:T[]};results?:T[]};
type Stats={jobs:number;open_jobs:number;applications:number;submitted:number;reviewing:number;shortlisted:number};
const nextStatuses:Record<string,string[]>={submitted:["reviewing","rejected"],reviewing:["shortlisted","rejected"],shortlisted:["hired","rejected"],rejected:[],hired:[]};
const statusLabels:Record<string,string>={submitted:"ثبت‌شده",reviewing:"در حال بررسی",shortlisted:"فهرست نهایی",rejected:"ردشده",hired:"استخدام‌شده"};
export default function EmployerPage(){
 const [stats,setStats]=useState<Stats|null>(null);
 const [jobs,setJobs]=useState<Job[]>([]);
 const [apps,setApps]=useState<Application[]>([]);
 const [error,setError]=useState("");
 const [title,setTitle]=useState("");
 const [department,setDepartment]=useState("");
 const [description,setDescription]=useState("");
 const [busy,setBusy]=useState(false);
 async function load(){
  const [s,j,a]=await Promise.all([
   api<Stats>("/api/v1/careers/employer/dashboard/"),
   api<Page<Job>>("/api/v1/careers/employer/jobs/"),
   api<Page<Application>>("/api/v1/careers/employer/applications/")
  ]);
  setStats(s);setJobs(j.data?.results||j.results||[]);setApps(a.data?.results||a.results||[]);
 }
 useEffect(()=>{load().catch(e=>setError(e.message));},[]);
 async function createJob(e:FormEvent){
  e.preventDefault();setBusy(true);setError("");
  try{
   await api("/api/v1/careers/employer/jobs/",{method:"POST",body:JSON.stringify({title,department,description,status:"draft",employment_type:"full_time"})});
   setTitle("");setDepartment("");setDescription("");await load();
  }catch(e){setError((e as Error).message);}finally{setBusy(false);}
 }
 async function updateStatus(id:string,status:string){
  setError("");
  try{await api(`/api/v1/careers/employer/applications/${id}/`,{method:"PATCH",body:JSON.stringify({status})});await load();}
  catch(e){setError((e as Error).message);}
 }
 async function updateJob(slug:string,status:string){
  setError("");
  try{await api(`/api/v1/careers/employer/jobs/${slug}/`,{method:"PATCH",body:JSON.stringify({status})});await load();}
  catch(e){setError((e as Error).message);}
 }
 async function archiveJob(slug:string){
  if(!window.confirm("این آگهی بایگانی شود؟"))return;
  try{await api(`/api/v1/careers/employer/jobs/${slug}/`,{method:"DELETE"});await load();}
  catch(e){setError((e as Error).message);}
 }
 return <><section className="page-head"><div className="container"><h1>پنل کارفرما</h1><p>مدیریت آگهی‌ها و بررسی درخواست‌های مرتبط با فرصت‌های شما</p></div></section><section className="page-content"><div className="container">
  {error&&<div className="notice notice-error">{error} — در صورت نداشتن دسترسی، با حساب کارفرما وارد شوید.</div>}
  {stats&&<div className="dashboard-grid">{[["همه آگهی‌ها",stats.jobs],["آگهی‌های باز",stats.open_jobs],["درخواست‌ها",stats.applications]].map(([label,value])=><div className="stat" key={label}><span>{label}</span><strong>{value}</strong></div>)}</div>}
  <div className="panel" style={{marginBottom:22}}><h2>ایجاد آگهی جدید</h2><form onSubmit={createJob}><div className="field"><label>عنوان شغلی</label><input required value={title} onChange={e=>setTitle(e.target.value)} /></div><div className="field"><label>واحد سازمانی</label><input required value={department} onChange={e=>setDepartment(e.target.value)} /></div><div className="field"><label>شرح موقعیت</label><textarea required value={description} onChange={e=>setDescription(e.target.value)} /></div><button className="button button-primary" disabled={busy}>ذخیره پیش‌نویس</button></form></div>
  <div className="panel" style={{marginBottom:22}}><h2>آگهی‌های من</h2>{jobs.length===0?<p className="loading">آگهی‌ای ثبت نشده است.</p>:<div className="table-wrap"><table><thead><tr><th>عنوان</th><th>واحد</th><th>وضعیت</th><th>عملیات</th></tr></thead><tbody>{jobs.map(j=><tr key={j.id}><td>{j.title}</td><td>{j.department}</td><td>{j.status}</td><td style={{display:"flex",gap:8}}>{j.status==="draft"&&<button className="button button-primary button-small" onClick={()=>updateJob(j.slug,"published")}>انتشار</button>}{j.status!=="archived"&&<button className="button button-outline button-small" onClick={()=>archiveJob(j.slug)}>بایگانی</button>}<Link className="text-link" href={`/jobs/${j.slug}`}>مشاهده</Link></td></tr>)}</tbody></table></div>}</div>
  <div className="panel"><h2>درخواست‌های استخدامی</h2>{apps.length===0?<p className="loading">درخواستی وجود ندارد.</p>:<div className="table-wrap"><table><thead><tr><th>متقاضی</th><th>شغل</th><th>ایمیل</th><th>وضعیت</th><th>اقدام</th><th>رزومه</th></tr></thead><tbody>{apps.map(a=><tr key={a.id}><td>{a.full_name}</td><td>{a.job_title}</td><td>{a.email}</td><td>{statusLabels[a.status]||a.status}</td><td><select value="" disabled={(nextStatuses[a.status]||[]).length===0} onChange={e=>e.target.value&&updateStatus(a.id,e.target.value)}><option value="">تغییر وضعیت</option>{(nextStatuses[a.status]||[]).map(status=><option key={status} value={status}>{statusLabels[status]}</option>)}</select></td><td><a className="text-link" href={apiUrl(`/api/v1/careers/employer/applications/${a.id}/resume/`)}>دانلود</a></td></tr>)}</tbody></table></div>}</div>
 </div></section></>;
}
