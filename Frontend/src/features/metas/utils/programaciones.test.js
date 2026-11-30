import { obtenerProximaProgramacion } from './programaciones';

describe('obtenerProximaProgramacion', () => {
  const hoy = '2026-11-28';

  it('devuelve la programación activa más próxima', () => {
    const programaciones = [
      {
        id_programacion_ahorro: 1,
        estado: 'ACTIVA',
        fecha_cobro: '2026-12-15',
        monto_periodico: 100000,
      },
      {
        id_programacion_ahorro: 2,
        estado: 'ACTIVA',
        fecha_cobro: '2026-12-01',
        monto_periodico: 250000,
      },
    ];

    const resultado = obtenerProximaProgramacion(programaciones, hoy);

    expect(resultado.id_programacion_ahorro).toBe(2);
  });

  it('ignora programaciones inactivas, sin fecha y con cobro ya pasado', () => {
    const programaciones = [
      { id_programacion_ahorro: 1, estado: 'PAUSADA', fecha_cobro: '2026-11-29' },
      { id_programacion_ahorro: 2, estado: 'ACTIVA', fecha_cobro: null },
      { id_programacion_ahorro: 3, estado: 'ACTIVA', fecha_cobro: '2026-11-27' },
      { id_programacion_ahorro: 4, estado: 'FINALIZADA', fecha_cobro: '2026-11-30' },
    ];

    expect(obtenerProximaProgramacion(programaciones, hoy)).toBeNull();
  });

  it('acepta fechas con hora y compara solo la parte de fecha', () => {
    const programaciones = [
      {
        id_programacion_ahorro: 1,
        estado: 'ACTIVA',
        fecha_cobro: '2026-11-30T00:00:00',
      },
    ];

    expect(obtenerProximaProgramacion(programaciones, hoy).id_programacion_ahorro).toBe(1);
  });
});
