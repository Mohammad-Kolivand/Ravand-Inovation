import {apiUrl} from "@/lib/api";
type Job={title:string;description:string;department:string;location:string};
export async function generateMetadata({params}:{params:Promise<{slug:string}>}){const {slug}=await params;try{const r=await fetch(apiUrl("/api/v1/careers/jobs/"+slug+"/"),{next:{revalidate:120}});if(r.ok){const j:Job=await r.json();return{title:j.title,description:j.description,openGraph:{title:j.title,description:j.description}};}}catch{}return{};}
export default function JobDetailLayout({children}:{children:React.ReactNode}){return children;}
