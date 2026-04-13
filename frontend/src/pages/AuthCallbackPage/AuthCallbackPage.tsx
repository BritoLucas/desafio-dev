import { useEffect } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'

export function AuthCallbackPage() {
  const [params] = useSearchParams()
  const navigate = useNavigate()

  useEffect(() => {
    const token = params.get('token')
    if (token) {
      localStorage.setItem('token', token)
      navigate('/stores', { replace: true })
    } else {
      navigate('/login', { replace: true })
    }
  }, [params, navigate])

  return <p>Autenticando...</p>
}
