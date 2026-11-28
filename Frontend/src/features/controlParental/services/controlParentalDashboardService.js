import { apiClient } from '../../../core/api/client';

const BASE_URL = '/control-parental/dashboard';
const SOLICITUDES_URL = '/control-parental/solicitudes-gasto';

export const controlParentalDashboardService = {
  listarHijos: () =>
    apiClient.get(`${BASE_URL}/hijos`),

  obtenerResumen: (idHijo) =>
    apiClient.get(
      `${BASE_URL}/hijos/${idHijo}/resumen`
    ),

  obtenerTransacciones: (idHijo, limite = 20) =>
    apiClient.get(
      `${BASE_URL}/hijos/${idHijo}/transacciones`,
      { limite }
    ),

  obtenerPermisos: (idHijo) =>
    apiClient.get(
      `${BASE_URL}/hijos/${idHijo}/permisos`
    ),

  obtenerAlertas: () =>
    apiClient.get(`${BASE_URL}/alertas`),

  obtenerAlertasHijo: (idHijo) =>
    apiClient.get(`${BASE_URL}/hijos/${idHijo}/alertas`),

  actualizarPermisos: (idHijo, permisos) =>
    apiClient.put(
      `${BASE_URL}/hijos/${idHijo}/permisos`,
      { permisos }
    ),

  listarSolicitudesPendientes: (idHijo) =>
    apiClient.get(
      SOLICITUDES_URL + '/pendientes',
      idHijo ? { id_dependiente: idHijo } : undefined
    ),

  aprobarSolicitud: (idSolicitud) =>
    apiClient.post(`${SOLICITUDES_URL}/${idSolicitud}/aprobar`),

  rechazarSolicitud: (idSolicitud) =>
    apiClient.post(`${SOLICITUDES_URL}/${idSolicitud}/rechazar`, {
      motivo: 'RECHAZADA',
    }),

  obtenerLimite: (idHijo) =>
    apiClient.get(`/control-parental/hijos/${idHijo}/limite`),

  guardarLimite: (idHijo, datos) =>
    apiClient.put(
      `/control-parental/hijos/${idHijo}/limite`,
      datos
    ),
};
