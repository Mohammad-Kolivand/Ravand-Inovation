import ProtectedPanel from "@/components/ProtectedPanel";
import SystemStatus from "@/components/SystemStatus";

export const metadata={title:"وضعیت سامانه | مدیر کل"};

export default function DirectorSystemPage(){
  return <ProtectedPanel allowed={["Director"]} title="وضعیت سامانه">
    <h1>وضعیت وب‌سایت و سامانه</h1>
    <p className="muted">بررسی دسترس‌پذیری API و سلامت سرویس‌ها.</p>
    <SystemStatus/>
  </ProtectedPanel>;
}
