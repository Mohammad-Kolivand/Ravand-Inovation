import ProtectedPanel from "@/components/ProtectedPanel";
import UserManager from "@/components/UserManager";

export const metadata={title:"مدیریت کاربران | مدیر کل"};

export default function DirectorUsersPage(){
  return <ProtectedPanel allowed={["Director"]} title="مدیریت کاربران">
    <h1>مدیریت کاربران و نقش‌ها</h1>
    <p className="muted">فقط مدیر کل می‌تواند حساب‌های سازمانی و سطح دسترسی آن‌ها را مدیریت کند. حساب مدیر کل از این بخش قابل تغییر یا غیرفعال‌سازی نیست.</p>
    <UserManager/>
  </ProtectedPanel>;
}
