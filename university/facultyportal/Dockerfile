# Use Node.js 18 Alpine as base image
FROM node:18-alpine

# Install build dependencies for native modules
RUN apk add --no-cache python3 make g++ curl

# Set working directory
WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies with platform-specific binaries
RUN npm install --platform=linux --arch=x64

# Copy source code
COPY . .

# Expose port
EXPOSE 5174

# Start development server
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "5174"]

