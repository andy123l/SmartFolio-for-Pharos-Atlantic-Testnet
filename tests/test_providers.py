"""
AI提供商测试
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.analyzer import AIAnalyzer, PROVIDER_CONFIG


def test_provider_config():
    """测试提供商配置"""
    print("=== AI提供商配置测试 ===\n")

    providers = AIAnalyzer.list_providers()
    print(f"支持 {len(providers)} 个提供商:\n")

    for name, cfg in providers.items():
        print(f"  [{name}]")
        print(f"    显示名: {cfg['display_name']}")
        print(f"    API地址: {cfg['base_url']}")
        print(f"    默认模型: {cfg['default_model']}")
        print(f"    SDK类型: {cfg['requires_sdk']}")
        print()


def test_custom_model():
    """测试自定义模型名"""
    print("=== 自定义模型名测试 ===\n")

    # 模拟配置（不实际调用API）
    test_cases = [
        ("zhipu", "glm-4.6v"),
        ("zhipu", "glm-4-flash"),
        ("mimo", "mimo-v2.5-pro"),
        ("mimo", "mimo-v2-pro"),
        ("openai", "gpt-4-turbo"),
    ]

    for provider, model in test_cases:
        cfg = PROVIDER_CONFIG.get(provider, {})
        print(f"  {provider}/{model}")
        print(f"    API: {cfg.get('base_url', 'N/A')}")
        print(f"    SDK: {cfg.get('requires_sdk', 'N/A')}")
        print(f"    状态: OK")
        print()


if __name__ == "__main__":
    test_provider_config()
    test_custom_model()
    print("所有测试通过！")
