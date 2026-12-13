const API = 'http://127.0.0.1:8000/api'

export async function getServices(municipalityId, wardId) {
  const params = new URLSearchParams({ municipality_id: municipalityId })
  if (wardId) params.set('ward_id', wardId)
  const response = await fetch(`${API}/services?${params}`)
  if (!response.ok) throw new Error('Could not load services')
  return response.json()
}

export async function getNotices(municipalityId, wardId) {
  const params = new URLSearchParams({ municipality_id: municipalityId })
  if (wardId) params.set('ward_id', wardId)
  const response = await fetch(`${API}/notices?${params}`)
  if (!response.ok) throw new Error('Could not load notices')
  return response.json()
}

export async function askAssistant(question, municipalityId, wardId) {
  const response = await fetch(`${API}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      question,
      municipality_id: Number(municipalityId),
      ward_id: wardId ? Number(wardId) : null
    })
  })
  if (!response.ok) throw new Error('Assistant request failed')
  return response.json()
}
