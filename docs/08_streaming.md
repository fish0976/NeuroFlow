# 08. WebSocket 伪实时推理

公开 EEG 文件可以按照原始采样顺序分块回放，用于验证在线数据链路。

## 数据流

```text
PhysioNet Run 12 Epoch
  ↓ 每块 16 点，约 100 ms
WebSocket
  ↓ sequence 检查顺序
浏览器滚动波形
  ↓ 完成 4 秒窗口
CSP + LDA
  ↓
预测、真实标签、延迟
```

## sequence 字段

客户端使用 `sequence` 检查消息是否连续，并识别丢失、重复或乱序数据包。

## 运行

```powershell
.\run_fullstack.ps1
```

访问 `http://127.0.0.1:8020/`。
