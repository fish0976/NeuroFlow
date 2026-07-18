# NeuroFlow Web

NeuroFlow 的 Vue 3 前端。开发服务器通过 Vite 代理连接本地 FastAPI，生产构建由 FastAPI 提供静态文件。

```powershell
npm.cmd install
npm.cmd run dev
```

开发时打开 `http://127.0.0.1:5173`，并在另一个终端运行 NeuroFlow 后端。生产构建使用：

```powershell
npm.cmd run build
```

构建产物会放在 `dist/`，由后端根路由提供。实时数据通过 `/ws/stream` 接收，数据源和基准结果分别来自 `/api/sources` 与 `/api/benchmark`。
