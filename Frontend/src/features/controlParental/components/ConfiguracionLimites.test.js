import React, { act } from 'react';
import { createRoot } from 'react-dom/client';
import { Simulate } from 'react-dom/test-utils';
import { MENSAJE_MONTO_MAXIMO, MONTO_MAXIMO_COP } from '../../../core/utils/validarMonto';
import ConfiguracionLimites from './ConfiguracionLimites';

global.IS_REACT_ACT_ENVIRONMENT = true;

describe('ConfiguracionLimites', () => {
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

  const render = (onGuardar) => {
    act(() => {
      root.render(
        <ConfiguracionLimites limite={null} onGuardar={onGuardar} guardando={false} />,
      );
    });
  };

  const cambiar = (indice, valor) => {
    act(() => {
      Simulate.change(container.querySelectorAll('input[type="number"]')[indice], {
        target: { value: valor },
      });
    });
  };

  it('limita los campos de dinero al maximo soportado por la base de datos', () => {
    render(() => {});
    container.querySelectorAll('input[type="number"]').forEach((input) => {
      expect(input.getAttribute('max')).toBe(String(MONTO_MAXIMO_COP));
    });
  });

  it('muestra una alerta y no guarda cuando el monto supera el limite', () => {
    const onGuardar = jest.fn();
    render(onGuardar);
    cambiar(0, '10000000000');
    cambiar(1, '500000');

    act(() => {
      Simulate.submit(container.querySelector('form'));
    });

    expect(onGuardar).not.toHaveBeenCalled();
    expect(container.querySelector('[role="alert"]').textContent).toContain(MENSAJE_MONTO_MAXIMO);
  });

  it('guarda montos dentro del rango permitido', () => {
    const onGuardar = jest.fn();
    render(onGuardar);
    cambiar(0, '100000');
    cambiar(1, '500000');

    act(() => {
      Simulate.submit(container.querySelector('form'));
    });

    expect(onGuardar).toHaveBeenCalledWith(expect.objectContaining({
      limite_semanal: 100000,
      limite_mensual: 500000,
    }));
  });
});
