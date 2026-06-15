"""
投资组合分析测试
"""

import pytest
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.portfolio import PortfolioAnalyzer


class TestPortfolioAnalyzer:
    """投资组合分析器测试"""

    def setup_method(self):
        """测试前准备"""
        self.analyzer = PortfolioAnalyzer()

    def test_classify_token(self):
        """测试代币分类"""
        assert self.analyzer.classify_token("USDT") == "stablecoin"
        assert self.analyzer.classify_token("USDC") == "stablecoin"
        assert self.analyzer.classify_token("DAI") == "stablecoin"
        assert self.analyzer.classify_token("ETH") == "defi_token"
        assert self.analyzer.classify_token("UNI") == "defi_token"

    def test_calculate_risk_score_empty(self):
        """测试空投资组合的风险评分"""
        score = self.analyzer.calculate_risk_score([], 0)
        assert score == 0

    def test_calculate_risk_score_stable(self):
        """测试稳定币组合的风险评分"""
        assets = [
            {"symbol": "USDT", "value": 100, "type": "stablecoin"},
            {"symbol": "USDC", "value": 100, "type": "stablecoin"},
        ]
        score = self.analyzer.calculate_risk_score(assets, 200)
        assert score < 20  # 稳定币组合风险应该很低

    def test_calculate_risk_score_mixed(self):
        """测试混合组合的风险评分"""
        assets = [
            {"symbol": "USDT", "value": 50, "type": "stablecoin"},
            {"symbol": "UNI", "value": 50, "type": "defi_token"},
        ]
        score = self.analyzer.calculate_risk_score(assets, 100)
        assert 20 < score < 50  # 混合组合风险中等

    def test_calculate_diversification_score_single(self):
        """测试单一资产的分散度评分"""
        assets = [{"symbol": "USDT", "value": 100, "type": "stablecoin"}]
        score = self.analyzer.calculate_diversification_score(assets)
        assert score == 0  # 单一资产分散度为0

    def test_calculate_diversification_score_multiple(self):
        """测试多资产的分散度评分"""
        assets = [
            {"symbol": "USDT", "value": 50, "type": "stablecoin"},
            {"symbol": "ETH", "value": 50, "type": "defi_token"},
        ]
        score = self.analyzer.calculate_diversification_score(assets)
        assert score > 0  # 多资产分散度应该大于0

    def test_generate_recommendations_high_risk(self):
        """测试高风险组合的建议"""
        analysis = {
            "risk_score": 80,
            "diversification_score": 60,
            "asset_allocation": {
                "stablecoin": 10,
                "defi_token": 90
            }
        }
        recommendations = self.analyzer.generate_recommendations(analysis)
        assert any("风险较高" in r for r in recommendations)
        assert any("稳定币" in r for r in recommendations)

    def test_generate_recommendations_low_risk(self):
        """测试低风险组合的建议"""
        analysis = {
            "risk_score": 20,
            "diversification_score": 70,
            "asset_allocation": {
                "stablecoin": 50,
                "defi_token": 50
            }
        }
        recommendations = self.analyzer.generate_recommendations(analysis)
        assert any("风险较低" in r for r in recommendations)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
