FROM node:22-alpine

WORKDIR /app

# Copy dependency files first (Docker layer caching)
COPY package.json package-lock.json ./

# Install dependencies inside the image
RUN npm install

# Copy all app source code
COPY . .

# Expose port
EXPOSE 5173

# Start Vite dev server, bound to 0.0.0.0 for Docker
CMD ["npm", "run", "dev", "--", "--host"]
