import React from 'react';
import { formatMoney } from '../../../core/utils/format';
import {
  claseTipoAlerta,
  etiquetaTipoAlerta,
  formatearFechaAlerta,
} from '../utils/alertasParentales';
import './ListaAlertasParentales.css';


const ListaAlertasParentales = ({ alertas = [] }) => (
  <section className="cp-section" aria-label="Alertas parentales">
    <div className="cp-section-title">
      <div>
        <h3>Alertas parentales</h3>
        <p>Avisos de autorizaciones y consumo de límites de esta cuenta.</p>
      </div>
      <span className="cp-alert-count">{alertas.length}</span>
    </div>

    {!alertas.length ? (
      <p className="cp-muted">No hay alertas para esta cuenta.</p>
    ) : (
      <div className="cp-alert-list">
        {alertas.map((alerta, indice) => (
          <article
            className={`cp-alerta-card ${claseTipoAlerta(alerta.tipo_alerta)}`}
            key={`${alerta.tipo_alerta}-${alerta.id_solicitud || alerta.periodo || indice}`}
          >
            <header className="cp-alerta-card-header">
              <strong>{etiquetaTipoAlerta(alerta.tipo_alerta)}</strong>
              {formatearFechaAlerta(alerta.fecha) && (
                <small>{formatearFechaAlerta(alerta.fecha)}</small>
              )}
            </header>
            <p>{alerta.mensaje}</p>
            {alerta.consumo != null && alerta.limite != null && (
              <div className="cp-alerta-card-monto">
                <span>Consumo: {formatMoney(alerta.consumo)}</span>
                <span>Límite: {formatMoney(alerta.limite)}</span>
              </div>
            )}
          </article>
        ))}
      </div>
    )}
  </section>
);

export default ListaAlertasParentales;
