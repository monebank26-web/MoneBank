import { apiClient } from '../../../core/api/client';
import { controlParentalService as service } from './controlParentalServices';

jest.mock('../../../core/api/client', () => ({
  apiClient: {
    get: jest.fn(),
    post: jest.fn(),
  },
}));

describe('controlParentalService', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('consulta el estado efectivo de la cuenta', async () => {
    apiClient.get.mockResolvedValue({
      estado: 'independiente',
      puede_ver_control_parental: true,
    });

    const resultado = await service.obtenerEstado();

    expect(apiClient.get).toHaveBeenCalledWith(
      '/control-parental/estado'
    );
    expect(resultado.estado).toBe('independiente');
  });

  it('solicita y confirma la vinculación', async () => {
    await service.solicitarVinculacion({
      correoHijo: 'hijo@correo.com',
      nombreHijo: 'Ana',
    });
    await service.confirmarVinculacion('123456');

    expect(apiClient.post).toHaveBeenCalledWith(
      '/control-parental/vinculaciones',
      {
        correo_hijo: 'hijo@correo.com',
        nombre_hijo: 'Ana',
      }
    );
    expect(apiClient.post).toHaveBeenCalledWith(
      '/control-parental/vinculaciones/confirmar',
      { codigo: '123456' }
    );
  });
});
