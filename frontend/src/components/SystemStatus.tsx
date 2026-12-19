"use client";
import {useEffect,useState} from "react";
const API=(process.env.NEXT_PUBLIC_API_URL||"http://localhost:8000").replace(/\/$/,"");
type Check={ok:boolean;status:number;body?:unknown};
export default function SystemStatus(){const [live,setLive]=useState<Check|null>(null),[ready,setReady]=useState<Check|null>(null);
useEffect(()=>{const check=async(path:string):Promise<Check>=>{try{const r=await fetch(API+path,{cache:"no-store"});let body:unknown;try{body=await r.json();}catch{}return{ok:r.ok,status:r.status,body};}catch{return{ok:false,status:0};}};Promise.all([check("/health/live/"),check("/health/")]).then(([a,b])=>{setLive(a);setReady(b);});},[]);
const item=(name:string,data:Check|null)=><div className="panel-card"><b>{name}</b><span>{!data?"در حال بررسی...":data.ok?"سرویس در دسترس است":"سرویس در دسترس نیست"}</span><small>{data?"HTTP "+(data.status||"Unavailable"):""}</small></div>;
return <><div className="panel-cards">{item("وضعیت سرویس",live)}{item("آمادگی بک‌اند و پایگاه داده",ready)}</div><div className="panel-cards"><a className="panel-card" href={API+"/api/docs/"} target="_blank" rel="noreferrer"><b>مستندات API</b><span>مشاهده مستندات فنی</span></a><a className="panel-card" href={API+"/api/schema/"} target="_blank" rel="noreferrer"><b>قرارداد OpenAPI</b><span>دریافت schema سرویس‌ها</span></a></div></>}
