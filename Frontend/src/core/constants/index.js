
export const STORAGE_KEYS = {
  USER: 'mb_user',
  TOKEN: 'mb_token',
  CHAT_HISTORIAL: 'mb_chat_historial',
  TRANSACCIONES: 'mb_transacciones',
  USERS: 'mb_users',
  VINCULOS: 'mb_vinculos',
  THEME: 'mb_theme',
};

export const ROUTES = {
  HOME: '/',
  LOGIN: '/login',
  REGISTER: '/register',
  RECUPERAR: '/recuperar',
  DASHBOARD: '/dashboard',
  CHAT: '/chat',
  METAS: '/metas',
  LIMITES: '/limites',
  TRANSACCIONES: '/transacciones',
  ADMIN: '/admin',
  CONTROL_PARENTAL: '/control-parental',
  PERFIL: '/perfil',
  GRAFICAS: '/analitica/graficas',
  RESUMEN_SEMANAL: '/analitica/resumen-semanal',
  REPORTES: '/analitica/reportes',
};

export const ROLES = {
  ADMIN: 'administrador',
  PADRE: 'padre',
  HIJO: 'hijo',
  NORMAL: 'normal',
};

export const TIPOS_USUARIO = {
  PADRE: 1,
  HIJO: 2,
  INDEPENDIENTE: 3,
};

export const CORREO_ADMIN = 'admin@monebank.com';

export const PERIODOS_LIMITE = ['DIARIO', 'SEMANAL', 'MENSUAL'];
