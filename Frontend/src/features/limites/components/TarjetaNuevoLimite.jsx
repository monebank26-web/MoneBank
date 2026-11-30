import React from 'react';
import { Icon } from '@iconify/react';

const TarjetaNuevoLimite = ({ onClick }) => (
  <button type="button" className="tarjeta-nuevo-limite" onClick={onClick}>
    <span className="tarjeta-nuevo-limite__icono"><Icon icon="mdi:plus" width="24" /></span>
    <strong>Agregar nueva categoría</strong>
    <span>Define umbrales de seguridad para viajes, servicios, salud o inversiones.</span>
  </button>
);

export default TarjetaNuevoLimite;