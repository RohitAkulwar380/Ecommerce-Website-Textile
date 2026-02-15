/**
 * API Configuration
 * 
 * Centralized configuration for API requests.
 * Uses VITE_API_URL from .env if available.
 */

export const API_BASE_URL = import.meta.env.VITE_API_URL || '';

/**
 * Helper to get full API URL
 * @param {string} endpoint - The endpoint path (e.g., '/products/')
 * @returns {string} - Full URL (e.g., 'http://localhost:8000/api/products/')
 */
export const getApiUrl = (endpoint) => {
    // Remove leading slash if present to avoid double slashes when joining
    const cleanEndpoint = endpoint.startsWith('/') ? endpoint.slice(1) : endpoint;
    const cleanBase = API_BASE_URL.endsWith('/') ? API_BASE_URL.slice(0, -1) : API_BASE_URL;

    // Ensure we're targeting the /api/ prefix if not included in base or endpoint
    // If VITE_API_URL is http://localhost:8000, and endpoint is 'products',
    // we want http://localhost:8000/api/products/

    // Simplest approach: VITE_API_URL should be the origin (http://localhost:8000)
    // and we append /api/ + endpoint

    return `${cleanBase}/api/${cleanEndpoint}`;
};
