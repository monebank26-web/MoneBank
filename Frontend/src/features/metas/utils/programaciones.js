import { fechaLocalHoy } from '../../../core/utils/fechaLocal';

const fechaDe = (programacion) =>
  String(programacion?.fecha_cobro || '').slice(0, 10);

export const obtenerProximaProgramacion = (
  programaciones,
  hoy = fechaLocalHoy(),
) => {
  const candidatas = (Array.isArray(programaciones) ? programaciones : [])
    .filter((programacion) =>
      programacion?.estado === 'ACTIVA'
      && fechaDe(programacion)
      && fechaDe(programacion) >= hoy,
    )
    .map((programacion) => ({
      programacion,
      fecha: fechaDe(programacion),
    }))
    .sort((a, b) => a.fecha.localeCompare(b.fecha));

  return candidatas[0]?.programacion || null;
};
