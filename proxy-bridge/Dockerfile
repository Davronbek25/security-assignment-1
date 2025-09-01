FROM node:16-alpine

WORKDIR /app

# Copy package.json and package-lock.json
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy the rest of the application
COPY . .

# Make sure node_modules isn't overwritten by a volume mount
RUN if [ ! -d "node_modules" ] || [ -z "$(ls -A node_modules)" ]; then \
      echo "node_modules is missing or empty, installing dependencies..." && \
      npm install; \
    fi

EXPOSE 8080

CMD ["node", "server.js"]
