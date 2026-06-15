"""
投资组合分析模块
"""

from typing import Dict, List
import numpy as np

class PortfolioAnalyzer:
    """投资组合分析器"""

    def __init__(self):
        self.risk_factors = {
            "stablecoin": 0.1,      # 稳定币风险系数
            "defi_token": 0.6,      # DeFi代币风险系数
            "lp_position": 0.4,     # LP仓位风险系数
            "lending": 0.3,         # 借贷风险系数
            "staking": 0.2          # 质押风险系数
        }

    def analyze_portfolio(self, portfolio_data: Dict) -> Dict:
        """
        分析投资组合

        Args:
            portfolio_data: 投资组合数据

        Returns:
            分析结果
        """
        analysis = {
            "address": portfolio_data.get("address"),
            "total_value": 0,
            "asset_allocation": {},
            "risk_score": 0,
            "diversification_score": 0,
            "recommendations": []
        }

        # 计算总资产价值
        total_value = 0
        assets = []

        # 原生代币
        native_balance = portfolio_data.get("native_balance", {})
        if "balance" in native_balance:
            native_value = native_balance["balance"] * self.get_token_price("native")
            assets.append({
                "symbol": native_balance.get("symbol", "PHAROS"),
                "balance": native_balance["balance"],
                "value": native_value,
                "type": "native"
            })
            total_value += native_value

        # ERC20代币
        for token in portfolio_data.get("tokens", []):
            if "balance" in token:
                token_value = token["balance"] * self.get_token_price(token.get("symbol"))
                assets.append({
                    "symbol": token.get("symbol"),
                    "balance": token["balance"],
                    "value": token_value,
                    "type": self.classify_token(token.get("symbol"))
                })
                total_value += token_value

        analysis["total_value"] = total_value
        analysis["assets"] = assets

        # 计算资产配置比例
        if total_value > 0:
            for asset in assets:
                asset_type = asset["type"]
                if asset_type not in analysis["asset_allocation"]:
                    analysis["asset_allocation"][asset_type] = 0
                analysis["asset_allocation"][asset_type] += asset["value"] / total_value * 100

        # 计算风险评分
        analysis["risk_score"] = self.calculate_risk_score(assets, total_value)

        # 计算分散度评分
        analysis["diversification_score"] = self.calculate_diversification_score(assets)

        # 生成建议
        analysis["recommendations"] = self.generate_recommendations(analysis)

        return analysis

    def classify_token(self, symbol: str) -> str:
        """
        分类代币类型

        Args:
            symbol: 代币符号

        Returns:
            代币类型
        """
        stablecoins = ["USDT", "USDC", "DAI", "BUSD"]
        if symbol in stablecoins:
            return "stablecoin"
        else:
            return "defi_token"

    def get_token_price(self, symbol: str) -> float:
        """
        获取代币价格（需要接入价格API）

        Args:
            symbol: 代币符号

        Returns:
            价格
        """
        # TODO: 接入价格API
        prices = {
            "native": 1.0,  # PHAROS价格
            "USDT": 1.0,
            "USDC": 1.0,
            "WETH": 3000.0,
        }
        return prices.get(symbol, 0.0)

    def calculate_risk_score(self, assets: List[Dict], total_value: float) -> float:
        """
        计算风险评分（0-100，越高风险越大）

        Args:
            assets: 资产列表
            total_value: 总价值

        Returns:
            风险评分
        """
        if total_value == 0:
            return 0

        weighted_risk = 0
        for asset in assets:
            asset_type = asset["type"]
            risk_factor = self.risk_factors.get(asset_type, 0.5)
            weight = asset["value"] / total_value
            weighted_risk += risk_factor * weight

        return round(weighted_risk * 100, 2)

    def calculate_diversification_score(self, assets: List[Dict]) -> float:
        """
        计算分散度评分（0-100，越高越分散）

        Args:
            assets: 资产列表

        Returns:
            分散度评分
        """
        if len(assets) <= 1:
            return 0

        # 使用Herfindahl-Hirschman Index (HHI)计算集中度
        total_value = sum(a["value"] for a in assets)
        if total_value == 0:
            return 0

        hhi = sum((a["value"] / total_value) ** 2 for a in assets)

        # 转换为分散度评分（HHI越小，分散度越高）
        # HHI范围：1/n 到 1，其中n是资产数量
        max_hhi = 1
        min_hhi = 1 / len(assets)

        if max_hhi == min_hhi:
            return 50

        diversification = (max_hhi - hhi) / (max_hhi - min_hhi) * 100
        return round(max(0, min(100, diversification)), 2)

    def generate_recommendations(self, analysis: Dict) -> List[str]:
        """
        生成投资建议

        Args:
            analysis: 分析结果

        Returns:
            建议列表
        """
        recommendations = []

        # 风险评估建议
        risk_score = analysis.get("risk_score", 0)
        if risk_score > 70:
            recommendations.append("⚠️ 投资组合风险较高，建议增加稳定币配置")
        elif risk_score < 30:
            recommendations.append("✅ 投资组合风险较低，较为保守")

        # 分散度建议
        div_score = analysis.get("diversification_score", 0)
        if div_score < 30:
            recommendations.append("⚠️ 资产过于集中，建议分散投资")
        elif div_score > 70:
            recommendations.append("✅ 资产配置较为分散")

        # 配置比例建议
        allocation = analysis.get("asset_allocation", {})
        stable_ratio = allocation.get("stablecoin", 0)

        if stable_ratio < 20:
            recommendations.append("💡 建议保持至少20%的稳定币作为安全垫")
        elif stable_ratio > 60:
            recommendations.append("💡 稳定币比例较高，可适当增加收益型资产")

        return recommendations

    def compare_portfolios(self, target: Dict, user: Dict) -> Dict:
        """
        对比两个投资组合

        Args:
            target: 目标投资组合
            user: 用户投资组合

        Returns:
            对比结果
        """
        comparison = {
            "target_value": target.get("total_value", 0),
            "user_value": user.get("total_value", 0),
            "value_ratio": 0,
            "allocation_diff": {},
            "suggestions": []
        }

        # 计算价值比例
        if user.get("total_value", 0) > 0:
            comparison["value_ratio"] = target.get("total_value", 0) / user.get("total_value", 0)

        # 对比配置差异
        target_alloc = target.get("asset_allocation", {})
        user_alloc = user.get("asset_allocation", {})

        for asset_type in set(list(target_alloc.keys()) + list(user_alloc.keys())):
            target_pct = target_alloc.get(asset_type, 0)
            user_pct = user_alloc.get(asset_type, 0)
            comparison["allocation_diff"][asset_type] = {
                "target": target_pct,
                "user": user_pct,
                "diff": target_pct - user_pct
            }

        return comparison
