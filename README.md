# DeFi Portfolio Analyzer Skill

Pharos链上DeFi投资组合分析Skill，支持AI驱动的投资建议。

## 功能特性

- ✅ 链上数据获取（余额、交易历史）
- ✅ 投资组合分析（资产配置、风险评分）
- ✅ AI投资建议生成
- ✅ 支持多种AI模型（OpenAI、Anthropic）
- ✅ 可作为Skill供其他Agent调用

## 快速开始

### 1. 安装依赖

```bash
cd DeFi-Portfolio-Analyzer
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
copy config\.env.example .env
# 编辑 .env 文件，填入你的API密钥
```

### 3. 运行分析

```bash
python -m src.main --target 0xYourTargetAddress --budget 100
```

### 参数说明

- `--target, -t`: 目标地址（必填）
- `--budget, -b`: 用户预算（默认: 100 USDT）
- `--config, -c`: 配置文件路径
- `--type`: 分析类型 (full/quick/risk_only)
- `--output, -o`: 输出文件路径

## 使用示例

```bash
# 完整分析
python -m src.main -t 0xYourTargetAddressHere -b 100 -o result.txt

# 快速分析（不含AI建议）
python -m src.main -t 0xYourTargetAddressHere --type quick

# 仅风险分析
python -m src.main -t 0xYourTargetAddressHere --type risk_only
```

## 作为Skill调用

```python
from src.main import DeFiPortfolioSkill

# 初始化
skill = DeFiPortfolioSkill("config/config.yaml")

# 执行分析
result = skill.execute({
    "target_address": "0x...",
    "user_budget": 100,
    "analysis_type": "full"
})

# 格式化输出
output = skill.format_output(result)
print(output)
```

## 项目结构

```
DeFi-Portfolio-Analyzer/
├── src/
│   ├── core/
│   │   ├── blockchain.py      # Pharos链交互
│   │   ├── portfolio.py       # 投资组合分析
│   │   └── analyzer.py        # AI分析引擎
│   └── main.py                # 主入口
├── config/
│   ├── config.yaml            # 配置文件
│   └── .env.example           # 环境变量示例
├── tests/                     # 测试文件
├── requirements.txt           # 依赖文件
└── README.md                  # 本文件
```

## 技术架构

1. **数据获取层**: 通过Web3获取Pharos链上数据
2. **分析层**: 计算投资组合指标（风险、分散度等）
3. **AI层**: 调用大模型生成投资建议
4. **输出层**: 格式化分析报告

## 支持的AI模型

| 提供商 | 模型 | 环境变量 |
|--------|------|---------|
| OpenAI | GPT-4, GPT-3.5 | OPENAI_API_KEY |
| Anthropic | Claude 3 | ANTHROPIC_API_KEY |

## 注意事项

⚠️ **免责声明**: 本工具仅供学习和研究使用，不构成投资建议。DeFi投资有风险，请谨慎投资。

## 开发计划

- [x] 基础框架搭建
- [ ] Pharos链数据获取完善
- [ ] DeFi协议集成
- [ ] 价格API接入
- [ ] 测试用例编写
- [ ] 文档完善
