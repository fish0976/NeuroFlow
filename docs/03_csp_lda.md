# 03. CSP + LDA 基线

## CSP

左右手运动想象的差异可能存在于多个通道的组合中。CSP 学习空间滤波器，使一类信号的投影方差增大、另一类减小，再将方差转换为特征。

## 代码位置

```text
backend/app/csp.py        # 空间滤波器
backend/app/lda.py        # 线性判别分类器
backend/app/csp_model.py  # 模型组合
```

调用链路：

```text
EEG → CSP.fit → CSP.transform → log variance → LDA.fit → label
```

## 运行

```powershell
.\run_csp.ps1
Invoke-RestMethod http://127.0.0.1:8003/api/train/csp -Method Post
```

## 实现检查

- CSP 只能使用训练集拟合。
- LDA 接收 CSP 特征，不直接接收原始 EEG。
- CSP 输入为 `trials × channels × time_points`。
- 推理阶段必须复用训练阶段得到的空间滤波器。
