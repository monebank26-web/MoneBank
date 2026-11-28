export const ETIQUETAS_TIPO_ALERTA = {
  SOLICITUD_PENDIENTE: 'Autorización pendiente',
  LIMITE_PREVENTIVO: 'Límite próximo',
  LIMITE_SUPERADO: 'Límite superado',
};

export const etiquetaTipoAlerta = (tipo) =>
  ETIQUETAS_TIPO_ALERTA[tipo] || tipo;

export const claseTipoAlerta = (tipo) => {
  if (tipo === 'SOLICITUD_PENDIENTE') return 'cp-alerta-card--pendiente';
  if (tipo === 'LIMITE_SUPERADO') return 'cp-alerta-card--superado';
  return 'cp-alerta-card--preventiva';
};

export const formatearFechaAlerta = (fecha) => {
  if (!fecha) return '';
  const fechaAlerta = new Date(fecha);
  if (Number.isNaN(fechaAlerta.getTime())) return '';
  return fechaAlerta.toLocaleString('es-CO', {
    day: '2-digit',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit',
  });
};
