import React, { act } from 'react';
import { createRoot } from 'react-dom/client';
import { formatFechaCorta, formatMoney } from '../../../core/utils/format';
import TarjetaRitmoAhorro from './TarjetaRitmoAhorro';

jest.mock('@iconify/react', () => ({
  Icon: () => null,
}));

global.IS_REACT_ACT_ENVIRONMENT = true;

describe('TarjetaRitmoAhorro', () => {
  let container;
  let root;

  beforeEach(() => {
    container = document.createElement('div');
    document.body.appendChild(container);
    root = createRoot(container);
  });

  afterEach(() => {
    act(() => root.unmount());
    container.remove();
  });

  const render = (props = {}) => {
    act(() => {
      root.render(
        <TarjetaRitmoAhorro
          resumen={{ cantidad_metas_en_curso: 2 }}
          loading={false}
          error=""
          onReintentar={() => {}}
          cargandoProgramaciones={false}
          {...props}
        />,
      );
    });
  };

  it('muestra el próximo aporte real con su valor', () => {
    render({
      proximaProgramacion: {
        nombre_ahorro: 'Viaje a la playa',
        monto_periodico: 250000,
        fecha_cobro: '2026-12-01',
      },
    });

    expect(container.textContent).toContain('Viaje a la playa');
    expect(container.textContent).toContain(formatMoney(250000));
    expect(container.textContent).toContain(formatFechaCorta('2026-12-01T00:00:00'));
    expect(container.textContent).not.toContain('programa el ahorro a tus metas');
  });

  it('muestra el mensaje cuando no hay próximo cobro activo', () => {
    render({ proximaProgramacion: null });

    expect(container.textContent).toContain('programa el ahorro a tus metas');
  });

  it('muestra cargando mientras consulta las programaciones', () => {
    render({ proximaProgramacion: null, cargandoProgramaciones: true });

    expect(container.textContent).toContain('Cargando…');
    expect(container.textContent).not.toContain('programa el ahorro a tus metas');
  });
});
