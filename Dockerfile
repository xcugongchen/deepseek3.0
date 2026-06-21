# 后端构建
FROM python:3.11-slim as backend

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY app/ ./app/
COPY data/ ./data/

# 创建数据目录
RUN mkdir -p /app/data/db /app/data/cache

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

# 前端构建阶段
FROM node:18-alpine as frontend-build

WORKDIR /web
COPY web/package*.json ./
RUN npm install
COPY web/ ./
RUN npm run build

# 生产阶段 - Nginx
FROM nginx:alpine as production

# 复制前端构建产物
COPY --from=frontend-build /web/dist /usr/share/nginx/html

# 复制 nginx 配置
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 复制后端
COPY --from=backend /app /app
COPY --from=backend /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages

# 安装 Python
RUN apk add --no-cache python3 py3-pip

EXPOSE 80

CMD ["sh", "-c", "cd /app && python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 & nginx -g 'daemon off;'"]
