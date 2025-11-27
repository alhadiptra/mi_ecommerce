FROM node:20

WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm install

# Install wait-for-it tanpa apt-get (cara aman)
ADD https://raw.githubusercontent.com/vishnubob/wait-for-it/master/wait-for-it.sh /wait-for-it.sh
RUN chmod +x /wait-for-it.sh

# Copy source code
COPY . .

EXPOSE 3000

# Jalankan service setelah menunggu MySQL
CMD ["/wait-for-it.sh", "product-db:3306", "--timeout=60", "--", "node", "app.js"]
