import React, { useState } from 'react';
import { Icon } from '@iconify/react';
import { NavLink, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../../core/context/AuthContext';
import { useTheme } from '../../core/context/ThemeContext';
import { ROUTES, TIPOS_USUARIO } from '../../core/constants';
import { esAdministrador } from '../../core/utils/permisos';
import { useEstadoControlParental } from '../../features/controlParental/hooks/useEstadoControlParental';

import logoMonebank from '../assets/logo-monebank.png';
import './MainLayout.css';

const MainLayout = ({ children }) => {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const esOscuro = theme === 'dark';
  const navigate = useNavigate();
  const location = useLocation();

  const [menuOpen, setMenuOpen] = useState(false);
  const [analiticaAbierta, setAnaliticaAbierta] = useState(false);
  const { estado: estadoParental } = useEstadoControlParental();

  const esAdmin = esAdministrador(user);

  // La visibilidad la decide el backend según el tipo real y los vínculos
  // activos. Mientras carga se usa el tipo de la sesión como referencia.
  const puedeVerControlParental = esAdmin
    ? false
    : estadoParental
      ? estadoParental.puede_ver_control_parental
      : Number(user?.id_tipo_usuario) !== TIPOS_USUARIO.HIJO;

  const handleLogout = () => {
    logout();
    navigate(ROUTES.LOGIN);
  };

  const irAlInicio = () => {
    navigate(ROUTES.HOME);
  };

  const elementosNav = [
    { to: ROUTES.DASHBOARD, label: 'Inicio', icono: <Icon icon="mdi:view-grid-outline" />, visible: !esAdmin },
    { to: ROUTES.CHAT, label: 'Asesor IA', icono: <Icon icon="mdi:creation" />, visible: !esAdmin },
    { to: ROUTES.METAS, label: 'Metas', icono: <Icon icon="mdi:flag-outline" />, visible: !esAdmin },
    { to: ROUTES.LIMITES, label: 'Límites', icono: <Icon icon="mdi:tune-variant" />, visible: !esAdmin },
    { to: ROUTES.TRANSACCIONES, label: 'Movimientos', icono: <Icon icon="mdi:receipt-text-outline" />, visible: !esAdmin },
    {
      to: ROUTES.CONTROL_PARENTAL,
      label: 'Control parental',
      icono: <Icon icon="mdi:human-male-child" />,
      visible: puedeVerControlParental,
    },
    {
      to: ROUTES.ADMIN,
      label: 'Usuarios',
      icono: <Icon icon="mdi:shield-account-outline" />,
      visible: esAdmin,
    },
  ].filter((elemento) => elemento.visible);
  const submenuAnalitica = [
    { to: ROUTES.GRAFICAS, label: 'Gráficas' },
    { to: ROUTES.RESUMEN_SEMANAL, label: 'Resumen semanal' },
  ];
  const analiticaActiva = submenuAnalitica.some((e) => location.pathname === e.to);

  const etiquetaRol = {
    administrador: 'Administrador',
    padre: 'Padre/Madre',
    hijo: 'Hijo/Hija',
    normal: '',
  }[user?.rol] || '';

  return (
    <div className="raiz-estructura">
      <aside className={`barra-lateral ${menuOpen ? 'barra-lateral--abierta' : ''}`}>
        <button
          className="marca-barra-lateral marca-barra-lateral--clickeable"
          onClick={irAlInicio}
          title="Volver a la página principal"
        >
          <img src={logoMonebank} alt="MoneBank" className="logo-barra-lateral" />
          <span className="nombre-barra-lateral">MoneBank</span>
        </button>

        <nav className="navegacion-barra-lateral">
          <p className="etiqueta-seccion-barra-lateral">
            Operativa &amp; gestión
          </p>

          {elementosNav.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `elemento-navegacion ${
                  isActive ? 'elemento-navegacion--activo' : ''
                }`
              }
              onClick={() => setMenuOpen(false)}
            >
              <span className="icono-navegacion">{item.icono}</span>
              <span className="etiqueta-navegacion">{item.label}</span>
            </NavLink>
          ))}

          {!esAdmin && (
            <div className="grupo-submenu">
              <button
                type="button"
                className={`elemento-navegacion submenu-toggle ${
                  analiticaActiva ? 'elemento-navegacion--activo' : ''
                }`}
                onClick={() => setAnaliticaAbierta(!analiticaAbierta)}
                aria-expanded={analiticaAbierta}
              >
                <span className="icono-navegacion"><Icon icon="mdi:chart-line" /></span>
                <span className="etiqueta-navegacion">Analítica</span>
                <span
                  className={`caret-submenu ${
                    analiticaAbierta ? 'caret-submenu--abierta' : ''
                  }`}
                >
                  <Icon icon="mdi:chevron-down" />
                </span>
              </button>

              {analiticaAbierta && (
                <div className="submenu-list">
                  {submenuAnalitica.map((sub) => (
                    <NavLink
                      key={sub.to}
                      to={sub.to}
                      className={({ isActive }) =>
                        `elemento-navegacion submenu-item ${
                          isActive ? 'elemento-navegacion--activo' : ''
                        }`
                      }
                      onClick={() => setMenuOpen(false)}
                    >
                      <span className="etiqueta-navegacion">
                        {sub.label}
                      </span>
                    </NavLink>
                  ))}
                </div>
              )}
            </div>
          )}

          <NavLink
            to={ROUTES.PERFIL}
            className={({ isActive }) =>
              `elemento-navegacion ${
                isActive ? 'elemento-navegacion--activo' : ''
              }`
            }
            onClick={() => setMenuOpen(false)}
          >
            <span className="icono-navegacion">
              <Icon icon="mdi:account-cog-outline" />
            </span>
            <span className="etiqueta-navegacion">Mi perfil</span>
          </NavLink>
        </nav>

        <div className="pie-barra-lateral">
          <div className="usuario-barra-lateral">
            <div className="avatar-usuario">
              {user?.nombres?.charAt(0).toUpperCase() || 'U'}
            </div>

            <div className="informacion-usuario">
              <p className="nombre-usuario">
                {user?.nombres} {user?.apellidos}
              </p>

              {etiquetaRol ? (
                <p className="rol-usuario">{etiquetaRol}</p>
              ) : (
                <p className="correo-usuario" title={user?.email}>
                  {user?.email}
                </p>
              )}
            </div>
          </div>

          <button
            className="boton-cerrar-sesion"
            onClick={handleLogout}
          >
            Cerrar sesión
          </button>
        </div>
      </aside>

      {menuOpen && (
        <div
          className="capa-fondo-movil"
          onClick={() => setMenuOpen(false)}
        />
      )}

      <main className="contenido-principal">
        <header className="barra-superior">
          <div className="identidad-barra-superior">
            <span className="marca-barra-superior">Cuenta bancaria</span>
          </div>

          <div className="accesos-barra-superior">
            <NavLink
              to={ROUTES.PERFIL}
              className={({ isActive }) =>
                `acceso-barra-superior ${
                  isActive ? 'acceso-barra-superior--activo' : ''
                }`
              }
              title="Ir a Mi perfil"
            >
              <Icon icon="mdi:account-outline" />
              <span>Mi perfil</span>
            </NavLink>

            <button
              type="button"
              className="acceso-barra-superior"
              onClick={toggleTheme}
              title={esOscuro ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro'}
              aria-label={esOscuro ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro'}
            >
              <Icon
                icon={
                  esOscuro
                    ? 'mdi:weather-sunny'
                    : 'mdi:weather-night'
                }
              />
            </button>
          </div>
        </header>

        <header className="encabezado-movil">
          <button
            className="boton-menu-hamburguesa"
            onClick={() => setMenuOpen(!menuOpen)}
          >
            ☰
          </button>

          <span className="marca-encabezado-movil">MoneBank</span>
        </header>

        <div className="area-contenido">{children}</div>
      </main>
    </div>
  );
};

export default MainLayout;