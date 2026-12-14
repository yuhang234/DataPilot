# 构建阶段
FROM node:18-slim AS builder
WORKDIR /app

# 复制源代码
COPY . .

# npm registry 可通过构建参数覆盖；默认保留国内镜像以兼容本地部署。
ARG NPM_REGISTRY=https://registry.npmmirror.com
RUN npm config set registry ${NPM_REGISTRY}

# 安装依赖
RUN npm install

# 执行docker构建命令(放大 node 堆,避免 vite 构建 OOM:V8 默认上限在大型项目会 Aborted/core dumped)
RUN NODE_OPTIONS=--max-old-space-size=4096 npm run build:docker

# 运行阶段
FROM nginx:latest
WORKDIR /usr/share/nginx/html

# 复制构建产物
COPY --from=builder /app/dist .

# 暴露端口
EXPOSE 80

# 启动nginx
CMD ["nginx", "-g", "daemon off;"]