import { useState } from 'react'
import Login from './screens/Login.jsx'
import Alumno from './screens/Alumno.jsx'
import Operaciones from './screens/Operaciones.jsx'
import Vicerrector from './screens/Vicerrector.jsx'

const NAV = [
  { id: 'login', label: 'Ingreso' },
  { id: 'alumno', label: 'Alumno' },
  { id: 'operaciones', label: 'Operaciones' },
  { id: 'vicerrector', label: 'Vicerrector' },
]

export default function App() {
  const [screen, setScreen] = useState('login')

  const screens = {
    login: <Login />,
    alumno: <Alumno />,
    operaciones: <Operaciones />,
    vicerrector: <Vicerrector />,
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="brand">
          <div className="brand-dot" aria-hidden="true">
            AS
          </div>
          <div>
            <div className="brand-name">Alerta Sede</div>
            <div className="brand-sub">INACAP Sede Maipú</div>
          </div>
        </div>
        <nav className="nav" aria-label="Pantallas del sistema">
          {NAV.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`nav-btn ${screen === item.id ? 'active' : ''}`}
              onClick={() => setScreen(item.id)}
            >
              {item.label}
            </button>
          ))}
        </nav>
      </header>

      <main className="container">{screens[screen]}</main>
    </div>
  )
}
