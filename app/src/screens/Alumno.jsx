export default function Alumno() {
  return (
    <section className="card">
      <h1 className="screen-title">Vista Alumno</h1>
      <p className="screen-desc">
        Semáforo perimetral, alerta oficial recibida y reporte colaborativo con
        geolocalización.
      </p>

      <span className="badge badge-green">Semáforo: Normal</span>

      <div className="placeholder" style={{ marginTop: 16 }}>
        Semáforo + alerta recibida + botón «Reportar en terreno».
      </div>
    </section>
  )
}
