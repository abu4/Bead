# Zturn v0.1.3-beta

**Autonomous Research Platform + Ternary Circuit Lab / 自主研究平台 + 三进制电路实验室**

## 中文

本版本新增三进制历史时间线、中英双语界面、Ternary Circuit Lab 基础元件与 T-COMS 实验入口。

历史入口：`/history`
实验室：`/circuit`
注册：`/register`
登录：`/login`

## English

This release adds a bilingual ternary-computing history timeline, bilingual UI labels, a basic Ternary Circuit Lab, and T-COMS experiment entry points.

History: `/history`
Lab: `/circuit`
Register: `/register`
Login: `/login`

## Run

```bash
pip install -r requirements.txt
uvicorn zturn.api.server:app --reload
```

## Test

```bash
pytest -q
```

## Tri-Scratch / 三进制 Scratch 编程小游戏

Visit `/scratch` to build a program from ternary blocks such as `TRIT -1/0/+1`, `ADD`, `SUB`, `MUL`, `NOT`, `MAX`, `MIN`, and `PRINT`.

The blocks compile to a tiny ternary instruction set and execute in a local educational VM. The demo also feeds the result into a tiny ternary BitNet-style toy calculation. This is an educational VM, not Microsoft's BitNet/bitnet.cpp.



## Clean release

This archive contains source code only; generated databases, Python bytecode, and pytest caches are excluded.

## Included

- Registration / Login
- Research workspace
- Research API
- Ternary Circuit Lab
- Ternary computing history
- Bilingual Chinese / English UI
- Tri-Scratch editor, compiler, Trit VM, and educational BitNet-style demo
- Docker and CI configuration
