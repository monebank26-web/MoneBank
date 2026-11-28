import { apiClient } from '../../../core/api/client';
import { controlParentalDashboardService as service } from './controlParentalDashboardService';

jest.mock('../../../core/api/client', () => ({
  apiClient: {
    get: jest.fn(),
    post: jest.fn(),
    put: jest.fn(),
  },
}));

describe('controlParentalDashboardService', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('lista solicitudes pendientes filtradas por hijo', async () => {
    await service.listarSolicitudesPendientes(20);

    expect(apiClient.get).toHaveBeenCalledWith(
      '/control-parental/solicitudes-gasto/pendientes',
      { id_dependiente: 20 }
    );
  });

  it('aprueba y rechaza solicitudes', async () => {
    await service.aprobarSolicitud(5);
    await service.rechazarSolicitud(6);

    expect(apiClient.post).toHaveBeenCalledWith(
      '/control-parental/solicitudes-gasto/5/aprobar'
    );
    expect(apiClient.post).toHaveBeenCalledWith(
      '/control-parental/solicitudes-gasto/6/rechazar',
      { motivo: 'RECHAZADA' }
    );
  });

  it('consulta y guarda límites del hijo', async () => {
    const datos = {
      limite_semanal: 100000,
      limite_mensual: 400000,
      accion_exceso: 'REQUIERE_APROBACION',
      estado: 'ACTIVO',
    };

    await service.obtenerLimite(20);
    await service.guardarLimite(20, datos);

    expect(apiClient.get).toHaveBeenCalledWith(
      '/control-parental/hijos/20/limite'
    );
    expect(apiClient.put).toHaveBeenCalledWith(
      '/control-parental/hijos/20/limite',
      datos
    );
  });
});
