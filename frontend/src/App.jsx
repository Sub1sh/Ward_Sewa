import { useEffect, useState } from 'react'
import Header from './components/Header'
import ServiceList from './components/ServiceList'
import NoticeList from './components/NoticeList'
import Assistant from './components/Assistant'
import { getServices, getNotices } from './api'

export default function App() {
  const [services, setServices] = useState([])
  const [notices, setNotices] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    // Demo IDs: create municipality 1 and ward 1 in your database first.
    Promise.all([getServices(1, 1), getNotices(1, 1)])
      .then(([serviceData, noticeData]) => {
        setServices(serviceData); setNotices(noticeData)
      })
      .catch(() => setError('Could not connect to the API. Start the backend first.'))
  }, [])

  return <>
    <Header />
    <main>
      <section className="hero">
        <p className="eyebrow">DIGITAL CITIZEN SERVICE PORTAL</p>
        <h1>Ward services, made simpler.</h1>
        <p>Find verified service information, notices, and answers from your local ward.</p>
      </section>
      {error && <p className="error">{error}</p>}
      <ServiceList services={services} />
      <NoticeList notices={notices} />
      <Assistant />
    </main>
    <footer>Ward Sewa · Information should be verified by the relevant ward office.</footer>
  </>
}
