/**
 * Extracts the dominant color from an image URL.
 * 
 * @param {string} imageUrl - The source URL of the image
 * @returns {Promise<string>} - A Promise that resolves to the hex color string (e.g., "#FF0000")
 */
export const getDominantColor = (imageUrl) => {
    return new Promise((resolve, reject) => {
        const img = new Image();
        img.crossOrigin = "Anonymous";
        img.src = imageUrl;

        img.onload = () => {
            const canvas = document.createElement('canvas');
            const ctx = canvas.getContext('2d');

            // Resize for faster processing
            canvas.width = 50;
            canvas.height = 50;

            ctx.drawImage(img, 0, 0, 50, 50);

            try {
                const imageData = ctx.getImageData(0, 0, 50, 50).data;
                const colorCounts = {};
                let maxCount = 0;
                let dominantColor = '#000000';

                // Scan pixels (R, G, B, A)
                for (let i = 0; i < imageData.length; i += 4) {
                    const r = imageData[i];
                    const g = imageData[i + 1];
                    const b = imageData[i + 2];
                    const a = imageData[i + 3];

                    // Ignore transparent pixels
                    if (a < 128) continue;

                    // Ignore whites and near-whites (often backgrounds or highlights)
                    if (r > 240 && g > 240 && b > 240) continue;

                    // Ignore blacks and near-blacks (often shadows)
                    if (r < 15 && g < 15 && b < 15) continue;

                    // Quantize colors to group similar shades (round to nearest 20)
                    const step = 20;
                    const rQ = Math.round(r / step) * step;
                    const gQ = Math.round(g / step) * step;
                    const bQ = Math.round(b / step) * step;

                    const key = `${rQ},${gQ},${bQ}`;

                    if (!colorCounts[key]) {
                        colorCounts[key] = { count: 0, r: rQ, g: gQ, b: bQ };
                    }

                    colorCounts[key].count++;

                    if (colorCounts[key].count > maxCount) {
                        maxCount = colorCounts[key].count;
                        dominantColor = rgbToHex(colorCounts[key].r, colorCounts[key].g, colorCounts[key].b);
                    }
                }

                resolve(dominantColor);
            } catch (e) {
                console.error('Error extracting color:', e);
                resolve('#000000'); // Fallback
            }
        };

        img.onerror = (e) => {
            console.error('Error loading image for color extraction:', e);
            resolve('#000000');
        };
    });
};

/**
 * Helper to convert RGB to Hex
 */
function rgbToHex(r, g, b) {
    return "#" + ((1 << 24) + (r << 16) + (g << 8) + b).toString(16).slice(1).toUpperCase();
}

/**
 * Helper to determine if a color is light or dark
 * Returns true if the color is light (requiring dark text)
 */
export const isLightColor = (hex) => {
    const r = parseInt(hex.slice(1, 3), 16);
    const g = parseInt(hex.slice(3, 5), 16);
    const b = parseInt(hex.slice(5, 7), 16);

    // YIQ formula for contrast
    const yiq = ((r * 299) + (g * 587) + (b * 114)) / 1000;
    return yiq >= 128;
};
