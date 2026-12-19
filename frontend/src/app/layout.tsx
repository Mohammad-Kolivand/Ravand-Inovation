import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "روند نوآوری | Ravand Innovation",
  description: "وب‌سایت رسمی روند نوآوری و فرصت‌های همکاری"
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="fa" dir="rtl">
      <body>
        <header className="site-header">
          <div className="container nav-wrap">
            <Link href="/" className="brand"><span className="brand-mark">ر</span><span>روند <small>نوآوری</small></span></Link>
            <nav className="main-nav">
              <Link href="/">خانه</Link>
              <Link href="/jobs">فرصت‌های شغلی</Link>
              <Link href="/dashboard">پنل کارجو</Link>
              <Link href="/employer">پنل کارفرما</Link>
              <Link href="/admin">مدیریت</Link>
            </nav>
            <div className="nav-actions">
              <Link className="button button-outline button-small" href="/login">ورود</Link>
              <Link className="button button-primary button-small" href="/register">ثبت‌نام</Link>
            </div>
          </div>
        </header>
        <main>{children}</main>
        <footer className="site-footer">
          <div className="container footer-inner">
            <div><strong>روند نوآوری</strong><p>ایده‌ها را به راه‌حل‌های ماندگار تبدیل می‌کنیم.</p></div>
            <span>© {new Date().getFullYear()} Ravand Innovation</span>
          </div>
        </footer>
      </body>
    </html>
  );
}
