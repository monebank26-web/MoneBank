import { apiClient } from '../../../core/api/client';

const BASE_URL = '/control-parental/dependiente';

export const controlParentalDependienteService = {
  obtenerPanel: () =>
    apiClient.get(`${BASE_URL}/panel`),

  cancelarSolicitud: (idSolicitud) =>
    apiClient.post(
      `${BASE_URL}/solicitudes-gasto/${idSolicitud}/cancelar`
    ),

  obtenerHistorial: () =>
    apiClient.get('/control-parental/solicitudes-gasto/historial'),
};
