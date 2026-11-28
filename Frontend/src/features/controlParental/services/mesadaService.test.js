import { apiClient } from '../../../core/api/client';
import { mesadaService as service } from './mesadaService';

jest.mock('../../../core/api/client', () => ({
  apiClient: {
    get: jest.fn(),
    post: jest.fn(),
    put: jest.fn(),
    patch: jest.fn(),
    delete: jest.fn(),
  },
}));

describe('mesadaService', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('pausa la mesada del hijo', async () => {
    await service.cambiarEstado(4, 'PAUSADA');

    expect(apiClient.patch).toHaveBeenCalledWith(
      '/control-parental/dashboard/hijos/4/mesada/estado',
      { estado: 'PAUSADA' }
    );
  });

  it('reactiva la mesada del hijo', async () => {
    await service.cambiarEstado(4, 'ACTIVA');

    expect(apiClient.patch).toHaveBeenCalledWith(
      '/control-parental/dashboard/hijos/4/mesada/estado',
      { estado: 'ACTIVA' }
    );
  });
});
