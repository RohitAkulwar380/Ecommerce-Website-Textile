/**
 * Sanitizes image URLs returned by the API.
 * Django might return absolute URLs with internal docker hostnames (e.g. http://backend:8000/media/...)
 * which are not resolvable by the browser. This function converts them to relative paths.
 * 
 * @param {string} url - The image URL from the API
 * @returns {string} - The sanitized relative URL
 */
export const getImageUrl = (url) => {
    if (!url) return null;

    // If it's already a relative path, return it
    if (url.startsWith('/')) return url;

    // If it's a data URI (base64) or blob URL (preview), return it
    if (url.startsWith('data:') || url.startsWith('blob:')) return url;

    try {
        const urlObj = new URL(url);
        // If the host is 'backend' (docker service name) or 'localhost' (might differ in port),
        // we can strip the origin and use the pathname.
        // We generally always want the pathname for media files served by our own backend.
        if (urlObj.pathname.startsWith('/media/')) {
            return urlObj.pathname;
        }
        return url;
    } catch (e) {
        // If URL parsing fails, return original or try to fix simplistic cases
        return url;
    }
};
