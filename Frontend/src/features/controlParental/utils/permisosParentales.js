export const ETIQUETAS_PERMISOS = {
  CONSULTAR_PERFIL: 'Consultar perfil',
  CONSULTAR_SALDO: 'Consultar saldo',
  CONSULTAR_TRANSACCIONES: 'Consultar transacciones',
  CONSULTAR_AHORROS: 'Consultar ahorros',
  GESTIONAR_BOLSILLOS: 'Gestionar bolsillos',
  GESTIONAR_METAS: 'Gestionar metas',
  ASIGNAR_MESADA: 'Asignar mesada',
  ASIGNAR_RECOMPENSAS: 'Asignar recompensas',
  BLOQUEAR_GASTOS: 'Bloquear gastos',
};

export const etiquetaPermiso = (nombre) =>
  ETIQUETAS_PERMISOS[nombre] || nombre;

export const describirPermiso = (permiso) => {
  if (permiso.nombre_permiso === 'BLOQUEAR_GASTOS') {
    return permiso.permitido
      ? 'Bloqueo activo para gastos'
      : 'Gastos permitidos';
  }

  return permiso.permitido ? 'Permitido' : 'Bloqueado';
};

export const construirPayloadPermisos = (permisos) =>
  Object.fromEntries(
    permisos.map((permiso) => [permiso.nombre_permiso, Boolean(permiso.permitido)])
  );

export const hayCambiosEnPermisos = (actuales, iniciales) => {
  const estadoInicial = Object.fromEntries(
    iniciales.map((permiso) => [permiso.nombre_permiso, Boolean(permiso.permitido)])
  );

  return actuales.some(
    (permiso) =>
      estadoInicial[permiso.nombre_permiso] !== Boolean(permiso.permitido)
  );
};
