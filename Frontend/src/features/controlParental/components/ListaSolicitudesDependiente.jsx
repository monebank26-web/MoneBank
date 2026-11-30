import React from 'react';
import { formatMoney, formatFechaConHora } from '../../../core/utils/format';
import './ListaSolicitudesDependiente.css';


const ETIQUETAS_ESTADO = {
  PENDIENTE: 'Pendiente',
  APROBADA: 'Aprobada',
  RECHAZADA: 'Rechazada',
  CANCELADA: 'Cancelada',
};

export const etiquetaEstadoSolicitud = (estado) =>
  ETIQUETAS_ESTADO[estado] || estado;


const ListaSolicitudesDependiente = ({
  solicitudes = [],
  onCancelar,
  procesando = false,
}) => {
  if (!solicitudes.length) {
    return <p className="cp-muted">No tienes solicitudes registradas.</p>;
  }

  return (
    <div className="cp-dep-solicitudes">
      {solicitudes.map((solicitud) => (
        <article className="cp-dep-solicitud" key={solicitud.id_solicitud}>
          <header className="cp-dep-solicitud-header">
            <strong>
              {solicitud.descripcion || 'Solicitud de gasto'}
            </strong>
            <small>{formatFechaConHora(solicitud.fecha_creacion)}</small>
          </header>

          <div className="cp-dep-solicitud-detalle">
            <span>{formatMoney(solicitud.monto)}</span>
            <span className={`cp-dep-estado cp-dep-estado--${solicitud.estado.toLowerCase()}`}>
              {etiquetaEstadoSolicitud(solicitud.estado)}
            </span>
          </div>

          {solicitud.estado === 'PENDIENTE' && (
            <button
              type="button"
              className="cp-button-secondary"
              disabled={procesando}
              onClick={() => onCancelar(solicitud.id_solicitud)}
            >
              Cancelar solicitud
            </button>
          )}
        </article>
      ))}
    </div>
  );
};

export default ListaSolicitudesDependiente;
