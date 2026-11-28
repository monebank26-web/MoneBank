import { apiClient } from '../../../core/api/client';
import { controlParentalDependienteService as service } from './controlParentalDependienteService';

jest.mock('../../../core/api/client', () => ({
  apiClient: {
    get: jest.fn(),
    post: jest.fn(),
  },
}));

describe('controlParentalDependienteService', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('carga el panel del dependiente', async () => {
    await service.obtenerPanel();

    expect(apiClient.get).toHaveBeenCalledWith(
      '/control-parental/dependiente/panel'
    );
  });

  it('cancela una solicitud pendiente', async () => {
    await service.cancelarSolicitud(5);

    expect(apiClient.post).toHaveBeenCalledWith(
      '/control-parental/dependiente/solicitudes-gasto/5/cancelar'
    );
  });

  it('carga el historial de solicitudes', async () => {
    await service.obtenerHistorial();

    expect(apiClient.get).toHaveBeenCalledWith(
      '/control-parental/solicitudes-gasto/historial'
    );
  });
});
