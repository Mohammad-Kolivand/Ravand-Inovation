import ProtectedPanel from "@/components/ProtectedPanel";
import HRQueue from "@/components/HRQueue";

export const metadata={title:"منابع انسانی | مدیر کل"};

export default function DirectorPeoplePage(){
  return <ProtectedPanel allowed={["Director"]} title="مدیریت منابع انسانی">
    <span className="eyebrow">DIRECTOR PEOPLE CONTROL</span>
    <h1>مدیریت امور منابع انسانی</h1>
    <p className="muted">مدیر کل از فضای کاری اختصاصی خود بر درخواست‌های استخدام و مشاوره نظارت می‌کند؛ بدون ورود به پنل حساب منابع انسانی.</p>
    <h2>فرصت‌های شغلی</h2>
    <HRQueue kind="jobs"/>
    <h2>درخواست‌های استخدام</h2>
    <HRQueue kind="applications"/>
    <h2>درخواست‌های مشاوره</h2>
    <HRQueue kind="consultations"/>
  </ProtectedPanel>;
}
