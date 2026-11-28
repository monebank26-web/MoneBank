import { etiquetaEstadoSolicitud } from './ListaSolicitudesDependiente';

describe('etiquetaEstadoSolicitud', () => {
  test('traduce los estados conocidos', () => {
    expect(etiquetaEstadoSolicitud('PENDIENTE')).toBe('Pendiente');
    expect(etiquetaEstadoSolicitud('APROBADA')).toBe('Aprobada');
    expect(etiquetaEstadoSolicitud('RECHAZADA')).toBe('Rechazada');
    expect(etiquetaEstadoSolicitud('CANCELADA')).toBe('Cancelada');
  });

  test('conserva estados desconocidos', () => {
    expect(etiquetaEstadoSolicitud('OTRO')).toBe('OTRO');
  });
});
