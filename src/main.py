"""
DeFi Portfolio Analyzer - 主入口
"""

import os
import sys
import json
import yaml
from pathlib import Path
from typing import Dict, Optional

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.blockchain import BlockchainClient
from src.core.portfolio import PortfolioAnalyzer
from src.core.analyzer import AIAnalyzer


class DeFiPortfolioSkill:
    """DeFi投资组合分析Skill"""

    def __init__(self, config_path: Optional[str] = None):
        """
        初始化Skill

        Args:
            config_path: 配置文件路径
        """
        self.config = self._load_config(config_path)
        self._initialize_components()

    def _load_config(self, config_path: Optional[str]) -> Dict:
        """
        加载配置

        Args:
            config_path: 配置文件路径

        Returns:
            配置字典
        """
        # 默认配置
        default_config = {
            "pharos_rpc": "https://rpc.pharosnetwork.xyz",
            "ai_provider": "openai",
            "ai_model": "gpt-4",
            "ai_api_key": "",
            "log_level": "INFO"
        }

        # 尝试从配置文件加载
        if config_path and os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                file_config = yaml.safe_load(f)
                default_config.update(file_config)

        # 从环境变量加载（按优先级）
        api_key_envs = [
            "OPENAI_API_KEY",
            "ANTHROPIC_API_KEY",
            "ZHIPU_API_KEY",
            "MIMO_API_KEY",
            "AI_API_KEY"
        ]

        for env_var in api_key_envs:
            env_value = os.getenv(env_var)
            if env_value:
                default_config["ai_api_key"] = env_value
                break

        other_envs = {
            "PHAROS_RPC_URL": "pharos_rpc",
            "AI_PROVIDER": "ai_provider",
            "AI_MODEL": "ai_model",
            "AI_BASE_URL": "ai_base_url",
            "LOG_LEVEL": "log_level"
        }

        for env_var, config_key in other_envs.items():
            env_value = os.getenv(env_var)
            if env_value:
                default_config[config_key] = env_value

        return default_config

    def _initialize_components(self):
        """初始化组件"""
        try:
            self.blockchain = BlockchainClient(self.config["pharos_rpc"])
            self.analyzer = PortfolioAnalyzer()

            if self.config.get("ai_api_key"):
                self.ai = AIAnalyzer(
                    api_key=self.config["ai_api_key"],
                    provider=self.config.get("ai_provider", "openai"),
                    model=self.config.get("ai_model"),  # None则用默认
                    base_url=self.config.get("ai_base_url")  # None则用默认
                )
                print(f"✅ AI已初始化: {self.ai.display_name} / {self.ai.model}")
            else:
                self.ai = None
                print("⚠️ 未配置AI API密钥，AI分析功能不可用")

        except Exception as e:
            print(f"❌ 初始化失败: {e}")
            raise

    def execute(self, params: Dict) -> Dict:
        """
        执行分析

        Args:
            params: 参数字典
                - target_address: 目标地址
                - user_budget: 用户预算
                - analysis_type: 分析类型 (full, quick, risk_only)
                - context: 额外上下文

        Returns:
            分析结果
        """
        target_address = params.get("target_address")
        user_budget = params.get("user_budget", 100)
        analysis_type = params.get("analysis_type", "full")
        context = params.get("context")

        if not target_address:
            return {"error": "请提供目标地址"}

        print(f"📊 开始分析地址: {target_address}")
        print(f"💰 用户预算: ${user_budget:.2f}")

        # 1. 获取目标地址数据
        print("📥 获取链上数据...")
        target_portfolio = self.blockchain.get_portfolio(target_address)

        if "error" in target_portfolio:
            return {"error": f"获取数据失败: {target_portfolio['error']}"}

        # 2. 分析投资组合
        print("📈 分析投资组合...")
        target_analysis = self.analyzer.analyze_portfolio(target_portfolio)

        # 3. 生成AI建议（如果可用）
        user_strategy = None
        if self.ai and analysis_type == "full":
            print("🤖 生成AI投资建议...")
            user_strategy = self.ai.analyze_investment_strategy(
                target_analysis,
                user_budget,
                context
            )

        # 4. 构建结果
        result = {
            "target_address": target_address,
            "target_analysis": target_analysis,
            "user_budget": user_budget,
            "user_strategy": user_strategy,
            "analysis_type": analysis_type
        }

        return result

    def format_output(self, result: Dict) -> str:
        """
        格式化输出

        Args:
            result: 分析结果

        Returns:
            格式化的输出文本
        """
        output = []
        output.append("=" * 60)
        output.append("📊 DeFi投资组合分析报告")
        output.append("=" * 60)

        # 目标分析
        target = result.get("target_analysis", {})
        output.append(f"\n🎯 目标地址: {result.get('target_address')}")
        output.append(f"💰 总价值: ${target.get('total_value', 0):.2f}")
        output.append(f"⚠️ 风险评分: {target.get('risk_score', 0)}/100")
        output.append(f"📈 分散度: {target.get('diversification_score', 0)}/100")

        # 资产配置
        allocation = target.get("asset_allocation", {})
        if allocation:
            output.append("\n📋 资产配置:")
            for asset_type, percentage in allocation.items():
                output.append(f"  - {asset_type}: {percentage:.1f}%")

        # 建议
        recommendations = target.get("recommendations", [])
        if recommendations:
            output.append("\n💡 分析建议:")
            for rec in recommendations:
                output.append(f"  {rec}")

        # AI策略
        strategy = result.get("user_strategy")
        if strategy and "error" not in strategy:
            output.append("\n" + "=" * 60)
            output.append("🤖 AI投资策略")
            output.append("=" * 60)

            # 解释策略
            explanation = self.ai.explain_strategy(strategy)
            output.append(explanation)

        output.append("\n" + "=" * 60)
        output.append("⚠️ 免责声明: 以上分析仅供参考，不构成投资建议")
        output.append("=" * 60)

        return "\n".join(output)


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="DeFi Portfolio Analyzer Skill")
    parser.add_argument("--target", "-t", required=True, help="目标地址")
    parser.add_argument("--budget", "-b", type=float, default=100, help="用户预算 (默认: 100)")
    parser.add_argument("--config", "-c", help="配置文件路径")
    parser.add_argument("--type", choices=["full", "quick", "risk_only"], default="full", help="分析类型")
    parser.add_argument("--output", "-o", help="输出文件路径")
    parser.add_argument("--provider", "-p", choices=["openai", "anthropic", "zhipu", "mimo"],
                        help="AI提供商 (openai/anthropic/zhipu/mimo)")
    parser.add_argument("--model", "-m", help="模型名称 (如 gpt-4, claude-3, glm-4, mimo-v2.5-pro)")
    parser.add_argument("--api-key", help="API密钥")
    parser.add_argument("--base-url", help="自定义API地址")
    parser.add_argument("--list-providers", action="store_true", help="列出所有支持的AI提供商")

    args = parser.parse_args()

    # 列出提供商
    if args.list_providers:
        from src.core.analyzer import AIAnalyzer
        providers = AIAnalyzer.list_providers()
        print("\n支持的AI提供商:")
        print("-" * 60)
        for name, cfg in providers.items():
            print(f"  {name:12s} | {cfg['display_name']:20s} | 默认模型: {cfg['default_model']}")
        print("-" * 60)
        print("\n使用方式: --provider <name> --model <model> --api-key <key>")
        return

    # 覆盖配置（命令行参数优先）
    config_override = {}
    if args.provider:
        config_override["ai_provider"] = args.provider
    if args.model:
        config_override["ai_model"] = args.model
    if args.api_key:
        config_override["ai_api_key"] = args.api_key
    if args.base_url:
        config_override["ai_base_url"] = args.base_url

    # 初始化Skill
    skill = DeFiPortfolioSkill(args.config)
    skill.config.update(config_override)

    # 如果有新配置，重新初始化AI
    if config_override and skill.config.get("ai_api_key"):
        from src.core.analyzer import AIAnalyzer
        skill.ai = AIAnalyzer(
            api_key=skill.config["ai_api_key"],
            provider=skill.config.get("ai_provider", "openai"),
            model=skill.config.get("ai_model"),
            base_url=skill.config.get("ai_base_url")
        )

    # 执行分析
    params = {
        "target_address": args.target,
        "user_budget": args.budget,
        "analysis_type": args.type
    }

    result = skill.execute(params)

    # 格式化输出
    output = skill.format_output(result)

    # 输出结果
    print(output)

    # 保存到文件（如果指定）
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(output)
        print(f"\n✅ 结果已保存到: {args.output}")

    # 同时保存JSON格式
    json_output = args.output.replace('.txt', '.json') if args.output else 'result.json'
    with open(json_output, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"✅ JSON结果已保存到: {json_output}")


if __name__ == "__main__":
    main()
