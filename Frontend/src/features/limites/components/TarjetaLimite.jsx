import React from 'react';
import { Icon } from '@iconify/react';
import { formatMoney } from './ResumenPresupuesto';
import './TarjetaLimite.css';

const ETIQUETAS_PERIODO = { DIARIO: 'Diario', SEMANAL: 'Semanal', MENSUAL: 'Mensual' };
const ETIQUETA_GASTO = { DIARIO: 'Gastado hoy', SEMANAL: 'Gastado esta semana', MENSUAL: 'Gastado' };
const SUFIJO = { DIARIO: '/día', SEMANAL: '/sem', MENSUAL: '' };

// Icono según el nombre de la categoría (ajusta el mapa a tus categorías reales)
const ICONOS = [
  [/entreten|ocio/i, 'mdi:emoticon-happy-outline'],
  [/transp/i, 'mdi:bus'],
  [/aliment|super|comida|mercado/i, 'mdi:cart-outline'],
  [/salud/i, 'mdi:heart-pulse'],
  [/viaje/i, 'mdi:airplane'],
  [/servicio/i, 'mdi:lightning-bolt-outline'],
  [/educ/i, 'mdi:school-outline'],
];
const iconoDe = (nombre = '') => (ICONOS.find(([re]) => re.test(nombre)) || [null, 'mdi:tag-outline'])[1];

const textoReinicio = (periodo) => {
  if (periodo === 'DIARIO') return 'Corte: 23:59';
  if (periodo === 'SEMANAL') return 'Corte: Domingo';
  const hoy = new Date();
  const fin = new Date(hoy.getFullYear(), hoy.getMonth() + 1, 0);
  return `Reinicia en ${fin.getDate() - hoy.getDate()}d`;
};

const TarjetaLimite = ({ limite, onModificar }) => {
  const porcentaje = Number(limite.porcentaje_usado) || 0;
  const superado = porcentaje >= 100;
  const enAlerta = porcentaje >= 70 && !superado;
  const disponible = Number(limite.monto_disponible) || 0;
  const nivel = superado ? 'superado' : enAlerta ? 'alerta' : 'ok';
  const nombreCategoria = limite.nombre_categoria || limite.nombre;
  const estado = superado ? 'Límite superado' : enAlerta ? 'Cerca del tope' : porcentaje > 0 ? 'En consumo regular' : 'Sin consumos registrados';

  return (
    <article className={`tarjeta-limite ${superado ? 'tarjeta-limite--superado' : ''}`}>
      <header className="encabezado-tarjeta-limite">
        <span className="icono-tarjeta-limite"><Icon icon={iconoDe(nombreCategoria)} width="22" /></span>
        <div className="titulo-tarjeta-limite">
          <h3 className="nombre-tarjeta-limite">{nombreCategoria}</h3>
          <span className="periodo-limite">{ETIQUETAS_PERIODO[limite.periodo] || limite.periodo}</span>
        </div>
        {onModificar && (
          <button type="button" className="boton-modificar-limite" onClick={() => onModificar(limite)}>Modificar</button>
        )}
      </header>

      <div className="cifras-progreso-limite">
        <span className="tope-limite">{ETIQUETA_GASTO[limite.periodo] || 'Gastado'}</span>
        <span>
          <strong className={`gasto-actual-limite ${superado ? 'gasto-actual-limite--superado' : ''}`}>
            {formatMoney(limite.gasto_actual)}
          </strong>
          <span className="tope-limite"> / {formatMoney(limite.monto_limite)}{SUFIJO[limite.periodo]}</span>
        </span>
      </div>

      <div className="barra-progreso-limite">
        <div
          className={`relleno-progreso-limite relleno-progreso-limite--${nivel}`}
          style={{ width: `${Math.max(Math.min(porcentaje, 100), porcentaje > 0 ? 4 : 0)}%` }}
        />
      </div>

      <div className="cifras-progreso-limite">
        <span className="tope-limite">{Math.round(porcentaje)}% usado</span>
        <span className={`disponible-limite ${superado ? 'disponible-limite--superado' : ''}`}>
          {superado ? `Te pasaste por ${formatMoney(Math.abs(disponible))}` : `Disponible: ${formatMoney(disponible)}`}
        </span>
      </div>

      <footer className="pie-tarjeta-limite">
        <span className="estado-pie"><i className={`punto-estado punto-estado--${nivel}`} /> {estado}</span>
        <span>{textoReinicio(limite.periodo)}</span>
      </footer>
    </article>
  );
};

export default TarjetaLimite;