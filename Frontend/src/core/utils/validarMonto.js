export const MONTO_MAXIMO_COP = 9999999999.99;

export const MENSAJE_MONTO_MAXIMO =
  'El monto máximo permitido es $ 9.999.999.999,99 COP. Reduce el valor e inténtalo de nuevo.';

export const MENSAJE_MONTO_INVALIDO = 'Ingresa un monto válido con máximo 2 decimales.';

const FORMATO_MONTO = /^\d+(\.\d{1,2})?$/;

export const validarMonto = (valor, { permitirCero = false, requerido = true } = {}) => {
  const texto = String(valor ?? '').trim();

  if (!texto) {
    return requerido
      ? { valido: false, monto: null, mensaje: 'Ingresa un monto válido.' }
      : { valido: true, monto: 0, mensaje: '' };
  }

  if (!FORMATO_MONTO.test(texto)) {
    return {
      valido: false,
      monto: null,
      mensaje: texto.includes('e') || texto.includes('E')
        ? MENSAJE_MONTO_MAXIMO
        : MENSAJE_MONTO_INVALIDO,
    };
  }

  const monto = Number(texto);

  if (!Number.isFinite(monto) || monto > MONTO_MAXIMO_COP) {
    return { valido: false, monto: null, mensaje: MENSAJE_MONTO_MAXIMO };
  }

  if (permitirCero ? monto < 0 : monto <= 0) {
    return { valido: false, monto: null, mensaje: 'Ingresa un monto mayor a 0.' };
  }

  return { valido: true, monto, mensaje: '' };
};
