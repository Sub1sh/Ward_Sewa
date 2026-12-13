export default function NoticeList({ notices }) {
  return <section id="notices" className="section">
    <h2>Latest Notices</h2>
    {notices.length === 0 ? <p>No published notices found.</p> :
      notices.map(notice => <article className="notice" key={notice.id}>
        <h3>{notice.title}</h3><p>{notice.body}</p>
      </article>)}
  </section>
}
