# 构建阶段
# Current frontend dependencies require Node >=20.19; use the supported Node 22 LTS line.
FROM node:22-slim AS builder
WORKDIR /app

# 复制源代码
COPY . .

# 设置npm镜像源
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
