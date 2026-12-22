import Link from "next/link";
import ProtectedPanel from "@/components/ProtectedPanel";

export const metadata={title:"پنل مدیریت کل"};

export default function DirectorPage(){
  return <ProtectedPanel allowed={["Director"]} title="مدیریت کل">
    <span className="eyebrow">DIRECTOR CONTROL CENTER</span>
    <h1>مدیریت کل رواند</h1>
    <p className="muted">فضای اختصاصی مدیر کل برای مدیریت سامانه؛ بدون ورود به فضای کاری یا حساب سایر کاربران.</p>
    <div className="panel-cards">
      <Link className="panel-card" href="/director/content"><b>مدیریت محتوا</b><span>مدیریت محصولات و مقالات از فضای اختصاصی مدیر کل</span></Link>
      <Link className="panel-card" href="/director/people"><b>مدیریت منابع انسانی</b><span>نظارت بر استخدام و درخواست‌های مشاوره از فضای اختصاصی مدیر کل</span></Link>
      <Link className="panel-card" href="/director/users"><b>مدیریت کاربران و نقش‌ها</b><span>ایجاد حساب، تغییر نقش و مدیریت وضعیت دسترسی</span></Link>
      <Link className="panel-card" href="/director/system"><b>وضعیت وب‌سایت</b><span>گزارش‌ها و سلامت سامانه</span></Link>
      <Link className="panel-card" href="/director/messages"><b>پیام‌های عمومی</b><span>مشاهده و پیگیری پیام‌های تماس با شرکت</span></Link>
    </div>
  </ProtectedPanel>;
}
