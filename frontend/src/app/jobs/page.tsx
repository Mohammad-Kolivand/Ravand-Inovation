"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";

type Job = { id: string; title: string; slug: string; department: string; location: string; employment_type: string; description: string };
type JobResponse = { results?: Job[]; data?: { results?: Job[] } };

export default function JobsPage() {
  const [jobs,setJobs] = useState<Job[]>([]);
  const [query,setQuery] = useState("");
  const [loading,setLoading] = useState(true);
  const [error,setError] = useState("");
  useEffect(() => {
    api<JobResponse>("/api/v1/careers/jobs/")
      .then((result) => setJobs(result.results || result.data?.results || []))
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);
  const filtered = jobs.filter((job) => [job.title,job.department,job.location].join(" ").toLowerCase().includes(query.toLowerCase()));
  return <><section className="page-head"><div className="container"><h1>فرصت‌های شغلی</h1><p>فرصت مناسب خود را پیدا کنید و به جمع ما بپیوندید.</p></div></section><section className="page-content"><div className="container"><div className="toolbar"><input className="search-input" value={query} onChange={(e)=>setQuery(e.target.value)} placeholder="جست‌وجوی عنوان، واحد یا محل کار..." /></div>{loading?<p className="loading">در حال دریافت فرصت‌ها...</p>:error?<div className="notice notice-error">{error}</div>:filtered.length===0?<div className="empty-state">در حال حاضر فرصت شغلی منطبق با جست‌وجوی شما پیدا نشد.</div>:<div className="job-grid">{filtered.map((job)=><article className="job-card" key={job.id}><h3>{job.title}</h3><div className="job-meta"><span className="pill">{job.department}</span><span>{job.location || "محل کار توافقی"}</span><span>{job.employment_type}</span></div><p>{job.description.slice(0,150)}{job.description.length>150?"…":""}</p><Link className="text-link" href={`/jobs/${job.slug}`}>مشاهده جزئیات و ارسال درخواست ←</Link></article>)}</div>}</div></section></>;
}
