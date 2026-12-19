import ProtectedPanel from "@/components/ProtectedPanel";
import ContentManager from "@/components/ContentManager";

export const metadata={title:"مدیریت محتوا | مدیر کل"};

export default function DirectorContentPage(){
  return <ProtectedPanel allowed={["Director"]} title="مدیریت محتوا">
    <span className="eyebrow">DIRECTOR CONTENT CONTROL</span>
    <h1>مدیریت محتوای رواند</h1>
    <p className="muted">مدیر کل از فضای کاری اختصاصی خود، محصولات و مقالات را مدیریت می‌کند؛ بدون ورود به پنل حساب مدیر محتوا.</p>
    <h2>محصولات</h2>
    <ContentManager kind="products"/>
    <h2>مقالات</h2>
    <ContentManager kind="articles"/>
  </ProtectedPanel>;
}
