import {
  construirPayloadPermisos,
  describirPermiso,
  etiquetaPermiso,
  hayCambiosEnPermisos,
} from './permisosParentales';

describe('utilidades de permisos parentales', () => {
  test('usa una etiqueta legible o el nombre original', () => {
    expect(etiquetaPermiso('CONSULTAR_SALDO')).toBe('Consultar saldo');
    expect(etiquetaPermiso('PERMISO_NUEVO')).toBe('PERMISO_NUEVO');
  });

  test('describe el bloqueo de gastos según su estado', () => {
    expect(describirPermiso({ nombre_permiso: 'BLOQUEAR_GASTOS', permitido: true }))
      .toBe('Bloqueo activo para gastos');
    expect(describirPermiso({ nombre_permiso: 'BLOQUEAR_GASTOS', permitido: false }))
      .toBe('Gastos permitidos');
  });

  test('describe los permisos normales', () => {
    expect(describirPermiso({ nombre_permiso: 'CONSULTAR_SALDO', permitido: true }))
      .toBe('Permitido');
    expect(describirPermiso({ nombre_permiso: 'CONSULTAR_SALDO', permitido: false }))
      .toBe('Bloqueado');
  });

  test('construye el payload esperado por el backend', () => {
    const permisos = [
      { nombre_permiso: 'CONSULTAR_SALDO', permitido: true },
      { nombre_permiso: 'BLOQUEAR_GASTOS', permitido: false },
    ];

    expect(construirPayloadPermisos(permisos)).toEqual({
      CONSULTAR_SALDO: true,
      BLOQUEAR_GASTOS: false,
    });
  });

  test('detecta cambios solo cuando el estado difiere', () => {
    const iniciales = [
      { nombre_permiso: 'CONSULTAR_SALDO', permitido: true },
      { nombre_permiso: 'BLOQUEAR_GASTOS', permitido: false },
    ];
    const sinCambios = [
      { nombre_permiso: 'CONSULTAR_SALDO', permitido: true },
      { nombre_permiso: 'BLOQUEAR_GASTOS', permitido: false },
    ];
    const conCambios = [
      { nombre_permiso: 'CONSULTAR_SALDO', permitido: true },
      { nombre_permiso: 'BLOQUEAR_GASTOS', permitido: true },
    ];

    expect(hayCambiosEnPermisos(sinCambios, iniciales)).toBe(false);
    expect(hayCambiosEnPermisos(conCambios, iniciales)).toBe(true);
  });
});
