FROM node:24-bookworm-slim
WORKDIR /app
ARG BC_WEB_MODE=local_fixture
ENV NEXT_TELEMETRY_DISABLED=1 API_INTERNAL_URL=http://api:8000 NEXT_PUBLIC_BC_WEB_MODE=$BC_WEB_MODE
COPY package.json package-lock.json ./
COPY apps/web/package.json apps/web/package.json
RUN npm ci
COPY apps/web/ apps/web/
RUN npm run build --workspace @bidclarity/web
EXPOSE 3000
CMD ["npm", "run", "start", "--workspace", "@bidclarity/web"]
