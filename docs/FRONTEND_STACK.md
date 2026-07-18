# Frontend stack

NeuroFlow 的实时页面使用 Vue 3、Vite 和 Vue Router，和肿瘤分析项目保持一致。页面通过 Fetch 调用 FastAPI REST 接口，通过 WebSocket 接收 EEG 数据包、设备状态和模型预测。

## 本地开发

在一个终端启动后端：

```powershell
.\run_fullstack.ps1
```

需要单独调试 Vue 页面时，在另一个终端运行：

```powershell
cd frontend-vue
npm.cmd install
npm.cmd run dev
```

Vite 开发服务器会把 `/api` 和 `/ws` 转发到 `http://127.0.0.1:8020`。生产构建由 `run_fullstack.ps1` 自动完成，构建结果由 FastAPI 的 `/` 路由提供；原有的质量报告、模型对比和系统页面仍通过 `/quality`、`/static/real.html` 和 `/system` 访问。

## 目录说明

- `frontend-vue/`：Vue 3 源码和 Vite 配置
- `frontend/`：原有静态页面和兼容页面
- `backend/app/api_app.py`：选择 Vue 构建产物或旧首页，并提供 EEG WebSocket
