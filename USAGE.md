# 智囊团AI助手 - 快速开始指南

## 1. 安装依赖

```bash
cd wisdom-advisor
pip install -r requirements.txt
```

## 2. 配置API密钥

复制 `.env.example` 为 `.env` 并填入至少一个LLM提供商的API密钥:

```bash
cp .env.example .env
# 编辑 .env 文件
```

### 支持的模型

| 提供商 | 模型 | 层级 | 特点 |
|--------|------|------|------|
| OpenAI | gpt-4, gpt-3.5 | 旗舰/标准 | 推理能力强 |
| Anthropic | claude-3-opus, claude-3, claude-3-haiku | 旗舰/标准/轻量 | 长上下文、创意 |
| 通义千问 | qwen-max, qwen-plus, qwen-turbo | 旗舰/标准/轻量 | 中文优化 |
| 智谱GLM | glm-4, glm-3-turbo | 旗舰/标准 | 中文优化、低价 |
| DeepSeek | deepseek | 标准 | 代码、中文 |

## 3. 启动对话

```bash
python main.py chat
```

或者安装后使用命令:

```bash
pip install -e .
wisdom chat
```

### 启动选项

```bash
# 指定用户ID
wisdom chat --user my_user_id

# 指定模型
wisdom chat --model gpt-4
```

## 4. 核心功能

### 4.1 六角色智囊团

| 角色 | 名称 | 思维模型 | 适用场景 |
|------|------|----------|----------|
| strategist | 战略顾问 | 第一性原理、博弈论 | 长远规划、战略决策 |
| critic | 批判者 | 证伪思维、反向思考 | 发现盲点、风险预警 |
| innovator | 创新者 | SCAMPER、类比迁移 | 创意方案、打破常规 |
| prudent | 审慎官 | 事前验尸、风险清单 | 风险评估、应急预案 |
| analyst | 数据分析师 | 贝叶斯推理、决策树 | 量化分析、逻辑推理 |
| empath | 情感顾问 | 共情倾听、价值观澄清 | 情感洞察、人际关系 |

### 4.2 十大思维模型

```
SWOT分析 | 决策树 | 成本收益分析 | 第一性原理 | 贝叶斯推理
事前验尸 | 情景分析 | 优先级矩阵 | 六顶思考帽 | 逆向思维
```

### 4.3 四大记忆立方体

- **用户画像库**: 基本信息、价值观、决策偏好、风险偏好
- **决策档案库**: 决策场景、分析过程、结果追踪、复盘记录
- **对话洞见库**: 关键洞见、思维火花、方法论沉淀
- **知识图谱库**: 概念节点、因果关系、知识网络

## 5. 使用示例

### 基础对话

```
你: 我正在考虑是否换工作，帮我分析一下

智囊团: 我来帮你分析这个职业决策。让我先了解一些背景...

你: 我现在是产品经理，工作3年，收到一家创业公司的offer

智囊团: 这是一个典型的职业决策场景。让我用多维度框架来分析...
```

### 切换角色视角

```
你: role strategist

智囊团: 已切换为 [战略顾问] - 以全局视角审视问题

你: 从战略角度分析我是否应该加入这家创业公司

智囊团: [战略顾问视角]
从长期职业发展来看，我建议你从以下角度思考：
1. 创业公司的发展轨迹和行业定位
2. 你在其中的角色和成长空间
3. 职业品牌的建立机会
...
```

### 多视角分析

```
你: multi 我应该接受这个offer吗？

智囊团: 🔍 多视角分析

【战略顾问】
从战略角度，创业公司的核心价值在于...

【批判者】
我必须指出几个潜在风险：股权兑现条件、团队稳定性...

【审慎官】
最坏情况是公司6个月内倒闭，你需要准备...
```

### 决策分析

```
你: analyze 现在的两份工作offer怎么选

智囊团: 📊 决策分析结果

决策类型: career
复杂度: moderate

推荐思维框架:
• SWOT分析: 分析两份工作的优劣势
• 决策树: 评估各路径的期望值

摘要: 基于你过去的职业偏好和成长轨迹...
```

## 6. 可用命令

### 对话内命令

| 命令 | 说明 |
|------|------|
| `help` | 显示帮助信息 |
| `profile` | 查看用户画像 |
| `history` | 查看决策历史 |
| `roles` | 查看可用角色 |
| `stats` | 查看统计信息 |
| `clear` | 清空对话历史 |
| `export` | 导出记忆数据 |
| `role <角色>` | 切换角色视角 |
| `analyze <问题>` | 决策分析 |
| `multi <问题>` | 多视角分析 |
| `feedback <类型>` | 提供反馈 (positive/negative) |
| `quit` | 退出程序 |

### 命令行工具

```bash
# 启动交互式对话
wisdom chat

# 决策分析（非交互）
wisdom analyze "我应该跳槽吗"

# 查看/编辑用户画像
wisdom profile
wisdom profile --edit

# 查看决策历史
wisdom history --limit 20

# 导出记忆数据
wisdom export --output my_data.json

# 查看可用模型
wisdom models

# 查看统计信息
wisdom stats --user my_user_id
```

## 7. 配置选项

在 `.env` 文件中可配置:

```bash
# 运行环境
ENVIRONMENT=development

# 默认模型
DEFAULT_MODEL=gpt-3.5

# Token限制
DAILY_TOKEN_LIMIT=100000
ENABLE_TOKEN_MONITOR=true

# 功能开关
ENABLE_AUTO_PROFILE_UPDATE=true
ENABLE_AUTO_INSIGHT_EXTRACTION=true
ENABLE_PREFERENCE_LEARNING=true
ENABLE_GROWTH_TRACKING=true

# 日志级别
LOG_LEVEL=INFO
```

## 8. 数据存储

所有数据存储在 `data/` 目录:

```
data/
├── memories.db      # SQLite数据库
├── logs/            # 日志文件
│   └── wisdom_advisor_YYYY-MM-DD.log
└── exports/         # 导出数据
```

## 9. 进阶用法

### Python API

```python
from core.advisor import WisdomAdvisor

# 初始化
advisor = WisdomAdvisor(user_id="my_user", model_key="gpt-4")

# 对话
response = advisor.chat("帮我分析一个决策问题")

# 决策分析
result = advisor.analyze_decision("是否接受新offer")

# 多视角分析
result = advisor.multi_perspective_analysis("创业还是继续打工")

# 切换角色
advisor.switch_role("strategist")

# 获取用户画像
profile = advisor.get_user_profile()

# 提供反馈
advisor.provide_feedback("positive", {"role": "strategist"})

# 导出数据
data = advisor.export_memories()

# 关闭
advisor.close()
```

### 上下文管理器

```python
with WisdomAdvisor(user_id="my_user") as advisor:
    response = advisor.chat("分析我的职业选择")
    # 自动关闭
```

## 10. 常见问题

### Q: 如何让AI记住我的偏好？
A: 系统会自动从对话中学习你的偏好，你也可以使用 `feedback` 命令提供明确反馈。

### Q: 决策历史存储在哪里？
A: 默认使用SQLite本地存储，数据保存在 `data/memories.db`。

### Q: 如何更换模型？
A: 启动时使用 `--model` 参数，或在对话中重新初始化。

### Q: 支持离线使用吗？
A: 目前需要联网调用LLM API，暂不支持离线模式。

## 11. 更新日志

### v2.0.0
- ✨ 新增六角色智囊团系统
- ✨ 新增四大记忆立方体
- ✨ 新增十大思维模型
- ✨ 新增多视角分析模式
- ✨ 新增偏好学习系统
- 🚀 增强LLM客户端（Token监控、模型路由）
- 🚀 增强决策引擎（复杂度评估、自动模型选择）
- 💅 优化CLI界面（Rich美化、流式输出）

---

**提示**: 首次使用建议先运行 `wisdom chat` 进行交互式对话，系统会自动引导你建立用户画像。
