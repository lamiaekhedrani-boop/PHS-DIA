FROM node:24-alpine AS build
WORKDIR /src
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
ENV VITE_AUTH_ENABLED=true
RUN npm run build

FROM nginx:alpine
RUN apk add --no-cache --upgrade "brotli-libs>=1.2.1-r0"
COPY deploy/default.conf /etc/nginx/conf.d/default.conf
COPY --from=build /src/dist /usr/share/nginx/html
