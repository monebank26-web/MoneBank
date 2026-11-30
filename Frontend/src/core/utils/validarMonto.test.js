import {
  MENSAJE_MONTO_INVALIDO,
  MENSAJE_MONTO_MAXIMO,
  MONTO_MAXIMO_COP,
  validarMonto,
} from './validarMonto';

describe('validarMonto', () => {
  it('acepta el limite soportado por Numeric(12,2)', () => {
    expect(MONTO_MAXIMO_COP).toBe(9999999999.99);
    expect(validarMonto('9999999999.99')).toEqual({
      valido: true,
      monto: 9999999999.99,
      mensaje: '',
    });
  });

  it('rechaza montos por encima del limite con una alerta clara', () => {
    ['10000000000', '99999999999999999999', '1e30', '1E30'].forEach((valor) => {
      const resultado = validarMonto(valor);
      expect(resultado.valido).toBe(false);
      expect(resultado.mensaje).toBe(MENSAJE_MONTO_MAXIMO);
    });
  });

  it('rechaza mas de dos decimales, negativos y montos vacios', () => {
    expect(validarMonto('100.001').mensaje).toBe(MENSAJE_MONTO_INVALIDO);
    expect(validarMonto('-1').valido).toBe(false);
    expect(validarMonto('').valido).toBe(false);
  });

  it('permite cero solo cuando se indica', () => {
    expect(validarMonto('0', { permitirCero: true })).toEqual({
      valido: true,
      monto: 0,
      mensaje: '',
    });
    expect(validarMonto('0', { requerido: false, permitirCero: true }).valido).toBe(true);
    expect(validarMonto('').valido).toBe(false);
  });
});
