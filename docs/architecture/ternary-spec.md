# Zturn 三进制规范（第一版）

## 范围

本规范定义 Zturn 第一阶段的离散三进制逻辑语义。它不是电压模型，也不是
SPICE 模型；真实电气实现需要单独的工艺、阈值、电源和标准单元规范。

## Trit

Zturn 使用平衡三进制单元，取值只有：

```text
-1  NEGATIVE
 0  ZERO
+1  POSITIVE
```

软件接口禁止接受布尔值或 `-1、0、+1` 之外的整数作为 Trit。

## 基础逻辑

基础逻辑采用有序格语义：

```text
NOT(a)  = -a
AND     = min(all inputs)
OR      = max(all inputs)
NAND    = NOT(AND)
NOR     = NOT(OR)
```

所有门至少接收一个输入。输入顺序对这些组合门没有影响。

## 算术和选择

单 Trit 加法使用平衡三进制进位：

```text
total = a + b
total = sum + 3 * carry
```

因此 `-2 = +1 + 3 * -1`，`+2 = -1 + 3 * +1`。`ADD` 输出两个 Trit：
`sum` 和 `carry`。三值 MUX 使用三个数据输入，选择值 `-1、0、+1` 分别选择
`negative、zero、positive` 输入。

RTL 中的多输出 ADD 写作：

```text
assign {sum, carry} = ADD(a, b);
```

MUX 写作：

```text
assign y = MUX(negative, zero, positive, select);
```

## 尚未定义的内容

以下内容在确定编码和电气假设前不得写入实现：

- 多 Trit 数的级联加法和最终溢出
- `X` 未知态和 `Z` 高阻态
- 时钟、寄存器和时序收敛
- Trit 到二值 CMOS 的编码
- Trit 到物理电压的映射

## 兼容性要求

每个新运算必须同时提供：

1. 数学定义；
2. 完整真值表；
3. 纯核心实现；
4. 跨实现的 golden 测试向量。