"""
AI分析引擎模块
支持提供商: openai, anthropic, zhipu (智谱GLM), mimo (小米MiMo)
"""

from typing import Dict, Optional
import json

# 提供商配置
PROVIDER_CONFIG = {
    "openai": {
        "base_url": "https://api.openai.com/v1",
        "default_model": "gpt-4",
        "requires_sdk": "openai",
        "display_name": "OpenAI"
    },
    "anthropic": {
        "base_url": "https://api.anthropic.com",
        "default_model": "claude-3-sonnet-20240229",
        "requires_sdk": "anthropic",
        "display_name": "Anthropic Claude"
    },
    "zhipu": {
        "base_url": "https://open.bigmodel.cn/api/paas/v4",
        "default_model": "glm-4",
        "requires_sdk": "openai",
        "display_name": "智谱AI (GLM)"
    },
    "mimo": {
        "base_url": "https://token-plan-cn.xiaomimimo.com/v1",
        "default_model": "mimo-v2.5-pro",
        "requires_sdk": "openai",
        "display_name": "小米MiMo"
    }
}

class AIAnalyzer:
    """AI分析引擎"""

    def __init__(self, api_key: str, provider: str = "openai", model: Optional[str] = None, base_url: Optional[str] = None):
        """
        初始化AI分析器

        Args:
            api_key: API密钥
            provider: 提供商 (openai, anthropic, zhipu, mimo)
            model: 模型名称，为空则使用默认模型
            base_url: 自定义API地址，为空则使用提供商默认地址
        """
        self.api_key = api_key
        self.provider = provider.lower()

        # 获取提供商配置
        if self.provider not in PROVIDER_CONFIG:
            raise ValueError(f"不支持的AI提供商: {self.provider}，支持: {', '.join(PROVIDER_CONFIG.keys())}")

        provider_cfg = PROVIDER_CONFIG[self.provider]
        self.model = model or provider_cfg["default_model"]
        self.base_url = base_url or provider_cfg["base_url"]
        self.display_name = provider_cfg["display_name"]
        self.client = None

        self._initialize_client()

    def _initialize_client(self):
        """初始化AI客户端"""
        provider_cfg = PROVIDER_CONFIG[self.provider]
        sdk_type = provider_cfg["requires_sdk"]

        if sdk_type == "openai":
            # openai, zhipu, mimo 都使用 OpenAI 兼容接口
            try:
                from openai import OpenAI
                self.client = OpenAI(
                    api_key=self.api_key,
                    base_url=self.base_url
                )
            except ImportError:
                raise ImportError("请安装openai: pip install openai")

        elif self.provider == "anthropic":
            try:
                from anthropic import Anthropic
                self.client = Anthropic(api_key=self.api_key)
            except ImportError:
                raise ImportError("请安装anthropic: pip install anthropic")

    @staticmethod
    def list_providers() -> Dict[str, Dict]:
        """
        列出所有支持的提供商

        Returns:
            提供商配置字典
        """
        return PROVIDER_CONFIG.copy()

    def analyze_investment_strategy(
        self,
        target_analysis: Dict,
        user_budget: float,
        context: Optional[str] = None
    ) -> Dict:
        """
        生成投资策略

        Args:
            target_analysis: 目标地址分析结果
            user_budget: 用户预算
            context: 额外上下文信息

        Returns:
            投资策略
        """
        # 构建提示词
        prompt = self._build_prompt(target_analysis, user_budget, context)

        # 调用AI API
        response = self._call_ai(prompt)

        # 解析响应
        strategy = self._parse_response(response)

        return strategy

    def _build_prompt(self, target_analysis: Dict, user_budget: float, context: Optional[str]) -> str:
        """
        构建AI提示词

        Args:
            target_analysis: 目标分析结果
            user_budget: 用户预算
            context: 上下文

        Returns:
            提示词
        """
        prompt = f"""你是一个专业的DeFi投资顾问。请根据以下信息为用户制定投资策略。

## 目标地址投资组合分析

总价值: ${target_analysis.get('total_value', 0):.2f}

资产配置:
{json.dumps(target_analysis.get('asset_allocation', {}), indent=2)}

风险评分: {target_analysis.get('risk_score', 0)}/100
分散度评分: {target_analysis.get('diversification_score', 0)}/100

当前持仓:
{json.dumps(target_analysis.get('assets', []), indent=2)}

## 用户信息

投资预算: ${user_budget:.2f} USDT

{f"额外背景: {context}" if context else ""}

## 任务要求

请为用户制定一个适合其资金量的投资策略，要求：

1. **资金分配建议**: 建议如何分配{user_budget} USDT
2. **具体操作建议**: 买入什么代币、提供流动性等
3. **风险提示**: 投资风险和注意事项
4. **预期收益**: 预估年化收益率

请以JSON格式返回，包含以下字段：
{{
    "allocation": {{
        "stablecoin": 百分比,
        "native_token": 百分比,
        "defi_tokens": 百分比,
        "liquidity": 百分比
    }},
    "actions": [
        {{
            "type": "buy/provide_liquidity/stake/lend",
            "asset": "代币符号或交易对",
            "amount": 金额,
            "reason": "原因"
        }}
    ],
    "risk_level": "low/medium/high",
    "expected_apy": "预估年化收益率范围",
    "warnings": ["风险提示1", "风险提示2"]
}}"""

        return prompt

    def _call_ai(self, prompt: str) -> str:
        """
        调用AI API

        Args:
            prompt: 提示词

        Returns:
            AI响应
        """
        system_msg = "你是一个专业的DeFi投资顾问，擅长分析区块链投资组合并提供投资建议。请始终用中文回复。"

        try:
            if self.provider == "anthropic":
                # Anthropic Claude 使用独立SDK
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=2000,
                    system=system_msg,
                    messages=[
                        {"role": "user", "content": prompt}
                    ]
                )
                return response.content[0].text

            else:
                # openai / zhipu / mimo 都使用 OpenAI 兼容接口
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_msg},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_tokens=2000
                )
                return response.choices[0].message.content

        except Exception as e:
            return json.dumps({
                "error": f"AI API调用失败 ({self.display_name} / {self.model}): {str(e)}",
                "allocation": {},
                "actions": [],
                "risk_level": "unknown",
                "expected_apy": "N/A",
                "warnings": ["AI分析失败，请检查API配置"]
            })

    def _parse_response(self, response: str) -> Dict:
        """
        解析AI响应

        Args:
            response: AI响应文本

        Returns:
            解析后的策略
        """
        try:
            # 尝试提取JSON
            json_start = response.find('{')
            json_end = response.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                json_str = response[json_start:json_end]
                strategy = json.loads(json_str)
                return strategy
            else:
                # 如果没有找到JSON，返回原始响应
                return {
                    "raw_response": response,
                    "allocation": {},
                    "actions": [],
                    "risk_level": "unknown",
                    "expected_apy": "N/A",
                    "warnings": ["无法解析AI响应，请查看原始响应"]
                }

        except json.JSONDecodeError:
            return {
                "raw_response": response,
                "allocation": {},
                "actions": [],
                "risk_level": "unknown",
                "expected_apy": "N/A",
                "warnings": ["JSON解析失败，请查看原始响应"]
            }

    def explain_strategy(self, strategy: Dict) -> str:
        """
        生成策略说明文本

        Args:
            strategy: 投资策略

        Returns:
            说明文本
        """
        explanation = "## 投资策略说明\n\n"

        # 配置说明
        allocation = strategy.get("allocation", {})
        if allocation:
            explanation += "### 资产配置\n"
            for asset, pct in allocation.items():
                explanation += f"- {asset}: {pct}%\n"
            explanation += "\n"

        # 操作建议
        actions = strategy.get("actions", [])
        if actions:
            explanation += "### 具体操作\n"
            for i, action in enumerate(actions, 1):
                explanation += f"{i}. {action.get('type', '').upper()}: "
                explanation += f"{action.get('asset', '')} ${action.get('amount', 0):.2f}\n"
                explanation += f"   原因: {action.get('reason', '')}\n"
            explanation += "\n"

        # 风险等级
        risk_level = strategy.get("risk_level", "unknown")
        explanation += f"### 风险等级: {risk_level.upper()}\n\n"

        # 预期收益
        expected_apy = strategy.get("expected_apy", "N/A")
        explanation += f"### 预期年化收益率: {expected_apy}\n\n"

        # 风险提示
        warnings = strategy.get("warnings", [])
        if warnings:
            explanation += "### ⚠️ 风险提示\n"
            for warning in warnings:
                explanation += f"- {warning}\n"

        return explanation
