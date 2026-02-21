# 智囊团AI助手 (Wisdom Advisor)

个人专属的AI决策支持系统,具备长期记忆、多维度思维和成长学习能力。

## 核心特性

- **多角色思维**: 策略家、批判者、导师、创新者、伙伴五种视角
- **长期记忆**: 基于 MemOS 的记忆系统,记住你的偏好、决策历史和成长轨迹
- **多模型支持**: OpenAI、Claude、通义千问、智谱GLM等多种LLM
- **决策支持**: 从问题分析到决策建议的完整流程
- **成长学习**: 随着交互不断优化建议质量

## 快速开始

### 安装

```bash
cd wisdom-advisor
pip install -e .
```

### 配置

复制环境变量模板并填入API密钥:

```bash
cp .env.example .env
# 编辑 .env 文件,填入你的API密钥
```

### 运行

```bash
wisdom chat
```

## 项目结构

```
wisdom-advisor/
├── config/           # 配置文件
│   ├── settings.py         # 全局设置
│   ├── llm_config.py       # LLM配置
│   └── prompt_templates.py # 提示词模板
├── core/             # 核心模块
│   ├── advisor.py          # 主顾问类
│   ├── memory_system.py    # 记忆系统
│   ├── llm_client.py       # LLM客户端
│   └── decision_engine.py  # 决策引擎
├── memory/           # 记忆管理
│   ├── user_profile.py     # 用户画像
│   ├── decision_history.py # 决策历史
│   ├── cognitive_patterns.py # 认知模式
│   └── growth_tracker.py   # 成长追踪
├── utils/            # 工具函数
│   ├── memory_extractor.py # 记忆提取
│   ├── context_builder.py  # 上下文构建
│   └── logger.py           # 日志工具
├── cli/              # CLI接口
│   └── main.py             # 命令行入口
├── data/             # 数据存储
│   └── memories.db         # SQLite数据库
└── main.py           # 主程序入口
```

## 使用示例

```python
from core.advisor import WisdomAdvisor

advisor = WisdomAdvisor(user_id="user_001")
response = advisor.chat("我正在考虑是否换工作,帮我分析一下")
print(response)
```

## 开发计划

- [ ] CLI交互界面
- [ ] Web界面
- [ ] 多用户管理
- [ ] 决策模板库
- [ ] 记忆可视化
