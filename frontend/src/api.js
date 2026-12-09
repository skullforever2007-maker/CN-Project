export class ApiError extends Error {
  constructor(status, error) {
    super(typeof error === 'string' ? error : 'Request failed')
    this.status = status
    this.error = error
  }
}

export async function api(path, { method = 'GET', body } = {}) {
  const res = await fetch('/api/v1' + path, {
    method,
    credentials: 'same-origin',
    headers: body ? { 'Content-Type': 'application/json' } : {},
    body: body ? JSON.stringify(body) : undefined,
  })
  let json = null
  try { json = await res.json() } catch { /* not JSON */ }

  if (res.status === 401 && !path.startsWith('/auth/')) {
    window.location.assign('/login')
  }
  if (!res.ok || !json || json.success === false) {
    throw new ApiError(res.status, json ? json.error : null)
  }
  return json.data
}

export function errorText(e) {
  if (e.status === 403) return 'Not allowed.'
  if (e.status === 400 && Array.isArray(e.error)) {
    return e.error.map(x => {
      const field = Array.isArray(x.loc) ? x.loc[x.loc.length - 1] : ''
      return field ? `${field}: ${x.msg}` : x.msg
    }).join(' | ')
  }
  return e.message
}
