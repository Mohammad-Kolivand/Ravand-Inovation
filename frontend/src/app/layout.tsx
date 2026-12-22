import type {Metadata} from "next";
import Link from "next/link";
import AccountLink from "@/components/AccountLink";
import "./globals.css";

export const metadata:Metadata={metadataBase:new URL(process.env.NEXT_PUBLIC_SITE_URL||"http://localhost:3000"),title:{default:"رواند نوآوری | راهکارهای فناوری و زیرساخت",template:"%s | رواند نوآوری"},description:"رواند؛ همراه سازمان‌ها در تأمین تجهیزات و زیرساخت فناوری، راهکارهای نرم‌افزاری، خدمات فنی، مشاوره، امور مقرراتی و توسعه نرم‌افزار اختصاصی.",openGraph:{type:"website",locale:"fa_IR",siteName:"Ravand Innovation"},robots:{index:true,follow:true}};
const links=[["/","خانه"],["/about","درباره ما"],["/areas","حوزه‌های فعالیت"],["/products","محصولات"],["/articles","مقالات"],["/jobs","فرصت‌های شغلی"],["/contact","تماس با ما"],["/privacy","حریم خصوصی"]];

export default function RootLayout({children}:{children:React.ReactNode}){
  return <html lang="fa" dir="rtl"><body>
    <header className="site-header"><div className="container nav-wrap">
      <Link href="/" className="brand"><span className="brand-mark">ر</span><span>رواند <small>نوآوری و فناوری</small></span></Link>
      <nav className="main-nav">{links.map(([href,label])=><Link key={href} href={href}>{label}</Link>)}</nav>
      <div className="nav-actions">
        <Link href="/login" className="button button-outline button-small">ورود</Link>
        <AccountLink/>
      </div>
    </div></header>
    <main>{children}</main>
    <footer className="site-footer"><div className="container footer-grid">
      <div><Link href="/" className="brand"><span className="brand-mark">ر</span><span>رواند <small>نوآوری و فناوری</small></span></Link><p>همراه سازمان‌ها در انتخاب، تأمین، پیاده‌سازی و پشتیبانی راهکارهای فناوری.</p></div>
      <div><strong>دسترسی سریع</strong>{links.slice(1).map(([href,label])=><Link key={href} href={href}>{label}</Link>)}</div>
      <div><strong>ارتباط با رواند</strong><Link href="/contact">ثبت پیام و درخواست</Link><Link href="/jobs">فرصت‌های همکاری</Link><Link href="/login">ورود به حساب</Link></div>
    </div><div className="container footer-bottom">© {new Date().getFullYear()} Ravand Innovation. تمامی حقوق محفوظ است.</div></footer>
  </body></html>;
}
