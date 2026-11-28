import React from 'react';
import { Icon } from '@iconify/react';
import { formatMoney, formatFechaCorta, aNumero } from '../../../core/utils/format';
import './TarjetaRitmoAhorro.css';

const TarjetaRitmoAhorro = ({
  resumen,
  loading,
  error,
  onReintentar,
  proximaProgramacion,
  cargandoProgramaciones,
}) => {
  const metasEnCurso = aNumero(resumen.cantidad_metas_en_curso);
  const fechaProxima = proximaProgramacion
    ? `${String(proximaProgramacion.fecha_cobro).slice(0, 10)}T00:00:00`
    : null;

  return (
    <article className="tarjeta-ritmo-ahorro">
      <p className="etiqueta-ritmo-ahorro">Ritmo de ahorro</p>

      {loading ? (
        <div className="cifra-ritmo-ahorro carga-ritmo-ahorro">
          <span className="numero-ritmo-ahorro">Cargando…</span>
        </div>
      ) : error ? (
        <div className="error-ritmo-ahorro">
          <p>No se pudo cargar: {error}</p>
          <button className="boton-reintentar" onClick={onReintentar}>Reintentar</button>
        </div>
      ) : (
        <div className="cifra-ritmo-ahorro">
          <Icon icon="mdi:piggy-bank" className="icono-cerdito" />
          <span className="numero-ritmo-ahorro">{metasEnCurso}</span>
        </div>
      )}

      <div className="bloque-aporte-programado">
        <p className="etiqueta-aporte-programado">Próximo aporte programado</p>
        {cargandoProgramaciones ? (
          <p className="mensaje-aporte-programado">Cargando…</p>
        ) : proximaProgramacion ? (
          <>
            {proximaProgramacion.nombre_ahorro && (
              <span className="nombre-aporte-programado">{proximaProgramacion.nombre_ahorro}</span>
            )}
            <div className="cifras-aporte-programado">
              <span className="fecha-aporte-programado">{formatFechaCorta(fechaProxima)}</span>
              <span className="monto-aporte-programado">{formatMoney(proximaProgramacion.monto_periodico)}</span>
            </div>
          </>
        ) : (
          <p className="mensaje-aporte-programado">programa el ahorro a tus metas</p>
        )}
      </div>
    </article>
  );
};

export default TarjetaRitmoAhorro;