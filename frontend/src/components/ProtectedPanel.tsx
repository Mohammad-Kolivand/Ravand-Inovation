"use client";

import {ReactNode,useEffect,useState} from "react";
import {useRouter} from "next/navigation";
import {api} from "@/lib/api";

type User={username:string;email:string;roles:string[];first_name?:string;must_change_password?:boolean};

const API=(process.env.NEXT_PUBLIC_API_URL||"http://localhost:8000").replace(/\/$/,"");

function getWorkspace(roles:string[]) {
  if (roles.includes("Director")) return "/director";
  if (roles.includes("Content Admin")) return "/admin";
  if (roles.includes("HR Manager")) return "/hr";
  return "/dashboard";
}

export default function ProtectedPanel({allowed,title,children,allowAny=false,allowAll=false,allowPasswordChange=false}:{allowed:string[];title:string;children:ReactNode;allowAny?:boolean;allowAll?:boolean;allowPasswordChange?:boolean}) {
  const router=useRouter();
  const [user,setUser]=useState<User|null>(null);
  const [loading,setLoading]=useState(true);

  useEffect(()=>{
    let active=true;
    fetch(API+"/api/v1/auth/profile/",{credentials:"include",cache:"no-store"})
      .then(async response=>{
        if(!response.ok) throw new Error("auth");
        return response.json();
      })
      .then(data=>{
        const roles:string[]=Array.isArray(data.roles)?data.roles:[];
        if(data.must_change_password&&!allowPasswordChange) {
          if(active) router.replace("/account/security?required=1");
          return;
        }
        const isAllowed=allowAll || (allowAny ? roles.length===0 : allowed.some(role=>roles.includes(role)));
        if(!isAllowed) {
          if(active) router.replace(data.roles?.length ? getWorkspace(roles) : "/login");
          return;
        }
        if(active) setUser(data);
      })
      .catch(()=>{
        if(active) router.replace("/login");
      })
      .finally(()=>{
        if(active) setLoading(false);
      });
    return ()=>{active=false;};
  },[allowed.join("|"),allowAny,allowAll,allowPasswordChange,router]);

  async function signOut(){
    try { await api("/api/v1/auth/logout/",{method:"POST"}); }
    finally { router.replace("/login"); }
  }

  if(loading) return <div className="loading">در حال بررسی سطح دسترسی...</div>;
  if(!user) return <div className="loading">در حال انتقال به فضای مجاز حساب...</div>;

  const home=getWorkspace(user.roles||[]);

  return <div className="panel-shell">
    <aside className="panel-sidebar">
      <a className="brand" href="/">رواند <small>پنل سازمانی</small></a>
      <p>{user.first_name||user.username}</p>
      <a href="/">مشاهده وب‌سایت</a>
      <a href={home}>صفحه اصلی فضای کاری</a>
      <button type="button" className="panel-logout" onClick={signOut}>خروج از حساب</button>
    </aside>
    <section className="panel-main">
      <div className="panel-top"><span>RAVAND WORKSPACE</span><strong>{title}</strong></div>
      <div className="container panel-content">{children}</div>
    </section>
  </div>;
}
