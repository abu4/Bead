# Zturn 教学协议（第一版）

课程、Web、小程序和游戏不得自行定义验证规则。它们都使用同一份课程数据：

```text
lesson_id
input_vectors
expected_outputs
circuit_ir
rtl_source
```

## 验证原则

- 服务端保存课程目标，客户端只能提交设计结果。
- 电路、积木和 RTL 必须使用同一组输入向量。
- 每一行向量都返回 `inputs`、`expected`、`actual` 和 `passed`。
- 课程通过条件是所有向量通过，不是单个 LED 或页面状态通过。
- `circuit_ir` 使用版本化的 `zturn.ir.v1` schema。

## 演进规则

协议字段只能向后兼容地增加。破坏性变更必须提升 schema 版本，并保留旧版本
读取能力，直到所有已保存的课程结果完成迁移。