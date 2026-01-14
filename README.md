# PSGP - Paper Semantic Graph Protocol

PSGP v1.0 是一个用于表示科学论文逻辑和修辞结构的协议。本项目定义了一组 TypeScript Schema，可通过 quicktype 自动生成多种编程语言的类型安全代码。

## 快速开始

### 安装依赖

```bash
npm install
```

### 使用 quicktype 生成 Python 代码

#### 方式一：生成到 output 目录

```bash
npx quicktype schema.ts -o output/output.py --lang python
```

#### 方式二：使用完整路径

```bash
npx quicktype schema.ts -o ./output/psgp.py --lang python
```

#### 方式三：首先创建 output 目录（如果不存在）

```bash
mkdir -p output
npx quicktype schema.ts -o output/output.py --lang python
```

### 生成其他语言的代码

quicktype 支持多种编程语言，以下是一些常见的例子：

```bash
# Go
npx quicktype schema.ts -o output/output.go --lang go

# Java
npx quicktype schema.ts -o output/Output.java --lang java

# C#
npx quicktype schema.ts -o output/Output.cs --lang csharp

# C++
npx quicktype schema.ts -o output/output.cpp --lang cpp

# Rust
npx quicktype schema.ts -o output/output.rs --lang rust

# Swift
npx quicktype schema.ts -o output/output.swift --lang swift

# Kotlin
npx quicktype schema.ts -o output/output.kt --lang kotlin

# TypeScript
npx quicktype schema.ts -o output/output.ts --lang typescript
```

## 项目结构

- **schema.ts** - PSGP 的核心类型定义和枚举
- **package.json** - 项目配置和依赖管理
- **output/** - 生成的代码文件输出目录

## Schema 概览

### 核心组件

1. **枚举类型**
   - `NodeKind` - 节点类型（结构层、语义层、资产层）
   - `EdgeCategory` - 边的分类（修辞、逻辑、引用）
   - `EdgeType` - 特定关系类型（18种）

2. **数据类型**
   - `Position` - 文档位置定位符
   - `Range` - 范围（开始和结束位置）
   - `Entity` - 命名实体
   - `SemanticNode` - 语义图节点
   - `SemanticEdge` - 语义图边
   - `SemanticGraph` - 根对象（节点、边和审查评论）

## 使用示例（Python）

生成 Python 代码后，你可以这样使用：

```python
from output import SemanticGraph, SemanticNode, SemanticEdge, NodeKind, EdgeType

# 创建一个图节点
node = SemanticNode(
    id="node-1",
    kind=NodeKind.SENTENCE,
    content="This is an example sentence.",
    index=0,
    entities=[],
    location={"start": {"line": 0, "character": 0}, "end": {"line": 0, "character": 30}}
)

# 创建一个语义图
graph = SemanticGraph(
    docId="doc-1",
    version=1,
    nodes=[node],
    edges=[]
)
```

## 参考文档

更多关于 quicktype 的信息，请访问：https://quicktype.io/
