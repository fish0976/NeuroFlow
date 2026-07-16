# 04. PyTorch EEGNet

## 输入形状

```text
batch × 1 × channels × time_points
```

## 网络结构

```text
时间卷积
  ↓
空间深度卷积
  ↓
可分离卷积
  ↓
池化 + Dropout
  ↓
两分类输出
```

## 训练配置

- 固定随机种子。
- 独立训练、验证和测试划分。
- AdamW 优化器。
- Early Stopping。
- 保存验证集损失最低的 checkpoint。
- 测试集仅用于最终评估。

## 运行

```powershell
.\.venv\Scripts\python.exe scripts\train_eegnet.py
```

生成文件：

```text
models/eegnet_best.pt
models/eegnet_history.json
```
