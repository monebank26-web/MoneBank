import { apiClient } from '../../../core/api/client';

const ROLES_MAP = { 1: 'administrador', 2: 'normal' };

export const toFrontend = (u) => ({
  id: u.id_usuario,
  id_usuario: u.id_usuario,
  nombres: u.nombres,
  apellidos: u.apellidos,
  nombre: [u.nombres, u.apellidos].filter(Boolean).join(' ').trim(),
  email: u.correo,
  rol: ROLES_MAP[u.id_rol] || 'normal',
  id_rol: u.id_rol,
  id_tipo_usuario: u.id_tipo_usuario,
  fecha_creacion: u.fecha_creacion,
  estado: u.estado,
  motivo_bloqueo: u.motivo_bloqueo,
  fecha_bloqueo: u.fecha_bloqueo,
  fecha_desbloqueo: u.fecha_desbloqueo,
  bloqueo_temporal: Boolean(u.bloqueo_temporal),
});


export const authService = {
  login: async ({ email, password }) => {
  const data = await apiClient.post('/auth/login', {
    correo: email,
    contrasena: password,
  });

  return {
    id: data.usuario_id,
    id_usuario: data.usuario_id,
    nombres: data.nombres,
    apellidos: data.apellidos,
    email: data.correo,
    rol: ROLES_MAP[data.id_rol] || 'normal',
    id_tipo_usuario: data.id_tipo_usuario,
    fecha_creacion: data.fecha_creacion,
    access_token: data.access_token,
  };
},


  solicitarCodigoRecuperacion: async ({ email }) => {
    return apiClient.post('/auth/password-recovery/request', {
      correo: email,
    });
  },

  confirmarCodigoRecuperacion: async ({
    email,
    codigo,
    nuevaContrasena,
  }) => {
    return apiClient.post('/auth/password-recovery/confirm', {
      correo: email,
      codigo,
      nueva_contrasena: nuevaContrasena,
    });
  },

  register: async ({
    nombres,
    apellidos,
    email,
    password,
    idTipoUsuario,
    esMenor,
    consentimientoTutor,
  }) => {
    const data = await apiClient.post('/usuarios/', {
      nombres,
      apellidos,
      correo: email,
      contrasena: password,
      id_tipo_usuario: idTipoUsuario,
      es_menor: esMenor,
      consentimiento_tutor: consentimientoTutor,
    });
    return toFrontend(data);
  },

  obtenerUsuarioPorId: async (id) => {
    const data = await apiClient.get(`/usuarios/${id}`);
    return toFrontend(data);
  },

  // Paginado y filtrado en el servidor (HU-0036).
  // Devuelve { items, total, pagina, porPagina }.
  obtenerTodosLosUsuarios: async (filtros = {}) => {
    const data = await apiClient.get('/usuarios/', filtros);
    const items = (Array.isArray(data) ? data : data.items || []).map(toFrontend);

    return {
      items,
      total: data.total ?? items.length,
      pagina: data.pagina ?? 1,
      porPagina: data.por_pagina ?? filtros.por_pagina ?? items.length,
    };
  },

  eliminarUsuario: async (id) => {
    return apiClient.delete(`/usuarios/${id}`);
  },

  actualizarUsuario: async (id, datos) => {
    const payload = {};
    if (datos.nombres !== undefined) payload.nombres = datos.nombres;
    if (datos.apellidos !== undefined) payload.apellidos = datos.apellidos;
    if (datos.email !== undefined) payload.correo = datos.email;
    const data = await apiClient.put(`/usuarios/${id}`, payload);
    return toFrontend(data);
  },

  // ---------------------------------------------------------------------
  // NUEVO - HU-0037 (Bloqueo Temporal de Cuentas)
  // ---------------------------------------------------------------------
  bloquearUsuario: async (id, motivo) => {
    return apiClient.put(`/usuarios/${id}/bloquear`, { motivo });
  },

  desbloquearUsuario: async (id) => {
    return apiClient.put(`/usuarios/${id}/desbloquear`);
  },

  restablecerPasswordUsuario: async (id) => {
    return apiClient.post(`/usuarios/${id}/restablecer-password`);
  },

  cambiarPassword: async (contrasenaActual, contrasenaNueva) => {
    return apiClient.post('/auth/cambiar-password', {
      contrasena_actual: contrasenaActual,
      contrasena_nueva: contrasenaNueva,
    });
  },

  obtenerSaldo: async () => {
    const data = await apiClient.get('/cuentas/');
    const cuentas = Array.isArray(data) ? data : [];
    const cuenta = cuentas.find((c) => c.estado === 'ACTIVA') || cuentas[0];
    return cuenta
      ? { saldo: parseFloat(cuenta.saldo), id_cuenta: cuenta.id_cuenta }
      : { saldo: 0, id_cuenta: null };
  },
};