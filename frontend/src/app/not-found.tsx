import Link from "next/link";

export default function NotFound(){
 return <div className="form-shell"><div className="form-card"><h1>صفحه پیدا نشد</h1><p>نشانی موردنظر در دسترس نیست.</p><Link className="button button-primary" href="/">بازگشت به خانه</Link></div></div>;
}
