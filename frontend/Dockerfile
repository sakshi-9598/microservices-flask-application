# BUILD STAGE
FROM node:18 AS build

WORKDIR /app

#Layer 1
COPY package*.json .
RUN npm install

#Layer 2
COPY . .
RUN npm run build

#------------------------------------
# SERVE STAGE
FROM nginx:alpine

WORKDIR /usr/share/nginx/html

COPY --from=build /app/build .

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]

