import React from 'react';
import { Icon } from '@iconify/react';

export const formatMoney = (val) =>
  new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 }).format(Number(val) || 0);

const ResumenPresupuesto = ({ tope, consumido, margen, porcentaje, diasRestantes }) => (
  <section className="panel-limites">
    <header className="panel-limites__cabecera">
      <span className="panel-limites__titulo">
        <Icon icon="mdi:credit-card-outline" width="20" /> Presupuesto mensual activo
      </span>
      <span className="chip-limites chip-limites--dorado">Ciclo actual</span>
    </header>

    <div className="cifras-resumen">
      <div>
        <span className="etiqueta-resumen">Tope global asignado</span>
        <strong className="valor-resumen">{formatMoney(tope)}</strong>
      </div>
      <div>
        <span className="etiqueta-resumen">Consumido ({porcentaje.toFixed(1)}%)</span>
        <strong className="valor-resumen valor-resumen--dorado">{formatMoney(consumido)}</strong>
      </div>
      <div>
        <span className="etiqueta-resumen">Margen disponible</span>
        <strong className={`valor-resumen ${margen < 0 ? 'valor-resumen--rojo' : 'valor-resumen--azul'}`}>
          {formatMoney(margen)}
        </strong>
      </div>
    </div>

    <div className="capacidad-resumen">
      <div className="capacidad-resumen__fila">
        <span>Capacidad utilizada</span>
        <span><Icon icon="mdi:calendar-blank-outline" width="16" /> Quedan {diasRestantes} {diasRestantes === 1 ? 'día' : 'días'} en el ciclo</span>
      </div>
      <div className="barra-progreso-limite">
        <div className="relleno-progreso-limite relleno-progreso-limite--dorado" style={{ width: `${Math.min(porcentaje, 100)}%` }} />
      </div>
    </div>
  </section>
);

export default ResumenPresupuesto;