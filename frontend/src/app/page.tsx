import Link from "next/link";

const features = [
  ["✦", "راهکارهای هوشمند", "ترکیب تجربه، فناوری و نگاه مسئله‌محور برای ساخت راهکارهای کاربردی."],
  ["⌘", "توسعه و نوآوری", "تبدیل ایده‌ها به محصولات و خدمات دیجیتال قابل اتکا."],
  ["↗", "همکاری و رشد", "ایجاد فرصت برای همکاری با متخصصان و افراد علاقه‌مند."]
];

export default function HomePage() {
  return (
    <>
      <section className="hero">
        <div className="container hero-grid">
          <div>
            <span className="eyebrow">راهکارهای نوآورانه برای آینده</span>
            <h1>از ایده تا <span className="gradient-text">راهکارهای ماندگار</span></h1>
            <p>در روند نوآوری، فناوری و خلاقیت را کنار هم قرار می‌دهیم تا مسیرهای تازه‌ای برای رشد کسب‌وکارها و افراد بسازیم.</p>
            <div className="hero-actions">
              <Link href="/jobs" className="button button-primary">مشاهده فرصت‌های شغلی</Link>
              <Link href="/register" className="button button-outline">شروع همکاری</Link>
            </div>
          </div>
          <div className="hero-art" aria-label="Ravand Innovation">
            <div className="art-orbit">ر</div>
            <div className="art-card"><strong>Ravand Innovation</strong><p>فناوری، خلاقیت و حرکت رو به جلو</p></div>
          </div>
        </div>
      </section>
      <section className="section">
        <div className="container">
          <div className="section-heading"><div><h2>نگاه ما به نوآوری</h2><p>ساختن راه‌حل‌هایی که اثر واقعی ایجاد می‌کنند.</p></div></div>
          <div className="feature-grid">{features.map(([icon,title,description])=><article className="feature" key={title}><div className="feature-icon">{icon}</div><h3>{title}</h3><p>{description}</p></article>)}</div>
        </div>
      </section>
      <section className="section section-soft">
        <div className="container section-heading"><div><h2>به تیم ما بپیوندید</h2><p>فرصت‌های شغلی را ببینید و مسیر همکاری را آغاز کنید.</p></div><Link href="/jobs" className="button button-primary">فرصت‌های شغلی</Link></div>
      </section>
    </>
  );
}
