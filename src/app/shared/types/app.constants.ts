export const APP_CONSTANTS = {
  APP_NAME: 'MGMT AI SDLC UI',
  VERSION: '0.0.1',
  AUTHOR: 'Tech Mahindra Ltd. - ISG',

  // API Constants
  API_TIMEOUT: 30000,
  RETRY_ATTEMPTS: 3,

  // UI Constants
  DEFAULT_PAGE_SIZE: 10,
  MAX_FILE_SIZE: 10 * 1024 * 1024, // 10MB
  SUPPORTED_FILE_TYPES: ['.pdf', '.doc', '.docx', '.txt', '.csv', '.xlsx'],

  // Session Constants
  SESSION_TIMEOUT: 30 * 60 * 1000, // 30 minutes
  TOKEN_REFRESH_THRESHOLD: 5 * 60 * 1000, // 5 minutes

  // Error Messages
  ERROR_MESSAGES: {
    GENERIC: 'An unexpected error occurred. Please try again.',
    NETWORK: 'Network error. Please check your connection.',
    UNAUTHORIZED: 'You are not authorized to perform this action.',
    SESSION_EXPIRED: 'Your session has expired. Please login again.',
    FILE_SIZE_EXCEEDED: 'File size exceeds the maximum limit of 10MB.',
    INVALID_FILE_TYPE: 'Invalid file type. Please select a supported file format.',
  },

  // Success Messages
  SUCCESS_MESSAGES: {
    SAVE: 'Data saved successfully.',
    UPDATE: 'Data updated successfully.',
    DELETE: 'Data deleted successfully.',
    UPLOAD: 'File uploaded successfully.',
  },
};

export const ROUTES = {
  HOME: '/',
  LOGIN: '/login',
  DASHBOARD: '/dashboard',
  PROFILE: '/profile',
  SETTINGS: '/settings',
};

export const STORAGE_KEYS = {
  TOKEN: 'auth_token',
  USER_PREFERENCES: 'user_preferences',
  THEME: 'selected_theme',
  LANGUAGE: 'selected_language',
};
