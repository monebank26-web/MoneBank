import React from 'react';
import { Icon } from '@iconify/react';
import { useTheme } from '../../../core/context/ThemeContext';

const SeccionApariencia = () => {
  const { theme, toggleTheme } = useTheme();

  const esOscuro = theme === 'dark';

  const seleccionarTema = (modo) => {
    if (theme !== modo) {
      toggleTheme();
    }
  };

  return (
    <section className="tarjeta-seccion-perfil tarjeta-apariencia-perfil">
      <div className="encabezado-seccion-perfil">
        <div className="titulo-con-icono-perfil">
          <span className="icono-tarjeta-perfil">
            <Icon icon="mdi:theme-light-dark" />
          </span>

          <div>
            <h3 className="titulo-seccion-perfil">
              Apariencia
            </h3>

            <p className="subtitulo-seccion-perfil">
              Preferencia visual de la plataforma
            </p>
          </div>
        </div>
      </div>

      <p className="descripcion-seguridad-perfil">
        Elige el aspecto con el que quieres ver MoneBank. Tu
        preferencia se guarda en este dispositivo.
      </p>

      <div
        className="selector-tema-perfil"
        role="group"
        aria-label="Modo de apariencia"
      >
        <button
          type="button"
          className={`boton-tema-perfil ${
            esOscuro ? 'boton-tema-perfil--activo' : ''
          }`}
          onClick={() => seleccionarTema('dark')}
          aria-pressed={esOscuro}
        >
          <Icon icon="mdi:weather-night" />
          Modo Oscuro
        </button>

        <button
          type="button"
          className={`boton-tema-perfil ${
            esOscuro ? '' : 'boton-tema-perfil--activo'
          }`}
          onClick={() => seleccionarTema('light')}
          aria-pressed={!esOscuro}
        >
          <Icon icon="mdi:weather-sunny" />
          Modo Claro
        </button>
      </div>
    </section>
  );
};

export default SeccionApariencia;
