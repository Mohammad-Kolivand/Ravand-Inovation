"use client";
import {ReactNode,useEffect,useState} from "react";
import {useRouter} from "next/navigation";import {api} from "@/lib/api";
type User={username:string;email:string;roles:string[];first_name?:string};
const API=(process.env.NEXT_PUBLIC_API_URL||"http://localhost:8000").replace(/\/$/,"");
export default function ProtectedPanel({allowed,title,children,allowAny=false}:{allowed:string[];title:string;children:ReactNode;allowAny?:boolean}){
const router=useRouter();const [user,setUser]=useState<User|null>(null);const [loading,setLoading]=useState(true);
useEffect(()=>{fetch(API+"/api/v1/auth/profile/",{credentials:"include",cache:"no-store"}).then(async r=>{if(!r.ok)throw Error("auth");return r.json();}).then(data=>{const roles:string[]=data.roles||[];if(!allowAny&&!allowed.some(role=>roles.includes(role))&&!roles.includes("Director"))throw Error("role");setUser(data);}).catch(()=>router.replace("/login?next="+encodeURIComponent(window.location.pathname))).finally(()=>setLoading(false));},[allowed,router]);
async function signOut(){try{await api("/api/v1/auth/logout/",{method:"POST"});}finally{router.replace("/login");}}
if(loading)return <div className="loading">در حال بررسی سطح دسترسی...</div>;if(!user)return <div className="loading">در حال انتقال به صفحه ورود...</div>;
return <div className="panel-shell"><aside className="panel-sidebar"><a className="brand" href="/">رواند <small>پنل سازمانی</small></a><p>{user.first_name||user.username}</p><a href="/">مشاهده وب‌سایت</a><a href="/dashboard">حساب کاربری</a><button type="button" className="panel-logout" onClick={signOut}>خروج از حساب</button></aside><section className="panel-main"><div className="panel-top"><span>RAVAND WORKSPACE</span><strong>{title}</strong></div><div className="container panel-content">{children}</div></section></div>}
