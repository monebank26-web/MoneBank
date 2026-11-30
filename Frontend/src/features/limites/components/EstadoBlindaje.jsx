import React from 'react';
import { Icon } from '@iconify/react';

const EstadoBlindaje = ({ enExceso, porcentaje, tope }) => {
  const seguro = enExceso === 0;
  return (
    <section className="panel-limites">
      <header className="panel-limites__cabecera">
        <span className="panel-limites__titulo">
          <Icon icon="mdi:shield-check-outline" width="20" /> Estado de blindaje
        </span>
        <span className={`punto-estado ${seguro ? 'punto-estado--ok' : 'punto-estado--alerta'}`} />
      </header>

      <span className={`chip-limites ${seguro ? 'chip-limites--ok' : 'chip-limites--alerta'}`}>
        {seguro ? 'En zona segura' : 'Atención requerida'}
      </span>
      <h3 className="blindaje-titulo">
        {enExceso} {enExceso === 1 ? 'categoría en exceso' : 'categorías en exceso'}
      </h3>
      <p className="blindaje-texto">
        {seguro
          ? tope > 0
            ? `Ninguna partida ha excedido el tope fijado. Conservas un margen de seguridad del ${Math.max(100 - porcentaje, 0).toFixed(1)}%.`
            : 'Ninguna partida ha excedido el tope fijado. Crea un límite mensual para ver tu margen de seguridad.'
          : 'Hay límites que superaron su tope. Revisa tus gastos de esas categorías.'}
      </p>
    </section>
  );
};

export default EstadoBlindaje;