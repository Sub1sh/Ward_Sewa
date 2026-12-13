export default function ServiceList({ services }) {
  return <section id="services" className="section">
    <h2>Ward Services</h2>
    {services.length === 0 ? <p>No verified services are available yet.</p> :
      <div className="cards">{services.map(service =>
        <article className="card" key={service.id}>
          <h3>{service.title}</h3><p>{service.description}</p>
          {service.required_documents && <p><b>Documents:</b> {service.required_documents}</p>}
          {service.fee && <p><b>Fee:</b> {service.fee}</p>}
          <small>Only use this information after confirming it with the ward office.</small>
        </article>
      )}</div>}
  </section>
}
