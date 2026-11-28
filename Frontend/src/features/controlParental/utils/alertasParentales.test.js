import {
  claseTipoAlerta,
  etiquetaTipoAlerta,
  formatearFechaAlerta,
} from './alertasParentales';

describe('utilidades de alertas parentales', () => {
  test('usa etiquetas legibles para los tipos conocidos', () => {
    expect(etiquetaTipoAlerta('SOLICITUD_PENDIENTE')).toBe('Autorización pendiente');
    expect(etiquetaTipoAlerta('LIMITE_SUPERADO')).toBe('Límite superado');
    expect(etiquetaTipoAlerta('OTRO')).toBe('OTRO');
  });

  test('asigna una clase visual por tipo de alerta', () => {
    expect(claseTipoAlerta('SOLICITUD_PENDIENTE')).toBe('cp-alerta-card--pendiente');
    expect(claseTipoAlerta('LIMITE_SUPERADO')).toBe('cp-alerta-card--superado');
    expect(claseTipoAlerta('LIMITE_PREVENTIVO')).toBe('cp-alerta-card--preventiva');
  });

  test('formatea fechas válidas y tolera valores vacíos', () => {
    expect(formatearFechaAlerta(null)).toBe('');
    expect(formatearFechaAlerta('no-fecha')).toBe('');
    expect(formatearFechaAlerta('2026-01-10T10:00:00')).not.toBe('');
  });
});
