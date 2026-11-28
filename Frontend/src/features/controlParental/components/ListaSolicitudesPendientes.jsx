import React from 'react';
import { formatMoney, formatFechaConHora } from '../../../core/utils/format';
import './ListaSolicitudesPendientes.css';


const ListaSolicitudesPendientes = ({
  solicitudes = [],
  onAprobar,
  onRechazar,
  procesando = false,
}) => {
  return (
    <section className="cp-section" aria-label="Solicitudes de gasto pendientes">
      <div className="cp-section-title">
        <div>
          <h3>Autorizaciones pendientes</h3>
          <p>Revisa y decide sobre los gastos que exceden los límites.</p>
        </div>
        <span className="cp-solicitud-count">{solicitudes.length}</span>
      </div>

      {!solicitudes.length ? (
        <p className="cp-muted">No hay solicitudes pendientes.</p>
      ) : (
        <div className="cp-solicitud-list">
          {solicitudes.map((solicitud) => (
            <article className="cp-solicitud-card" key={solicitud.id_solicitud}>
              <header className="cp-solicitud-card-header">
                <strong>
                  {solicitud.descripcion || 'Solicitud de gasto'}
                </strong>
                <small>{formatFechaConHora(solicitud.fecha_creacion)}</small>
              </header>

              <div className="cp-solicitud-monto">
                {formatMoney(solicitud.monto)}
              </div>

              <div className="cp-solicitud-actions">
                <button
                  type="button"
                  className="cp-solicitud-btn cp-solicitud-btn--aprobar"
                  disabled={procesando}
                  aria-busy={procesando}
                  onClick={() => onAprobar(solicitud.id_solicitud)}
                >
                  {procesando ? 'Aprobando...' : 'Aprobar'}
                </button>
                <button
                  type="button"
                  className="cp-solicitud-btn cp-solicitud-btn--rechazar"
                  disabled={procesando}
                  aria-busy={procesando}
                  onClick={() => onRechazar(solicitud.id_solicitud)}
                >
                  {procesando ? 'Rechazando...' : 'Rechazar'}
                </button>
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  );
};

export default ListaSolicitudesPendientes;
