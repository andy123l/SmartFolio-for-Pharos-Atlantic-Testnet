"""
Pharos链数据获取模块
"""

from web3 import Web3
from typing import Dict, List, Optional
import json

# ERC20标准ABI
ERC20_ABI = json.loads('''[
    {"constant":true,"inputs":[{"name":"_owner","type":"address"}],"name":"balanceOf","outputs":[{"name":"balance","type":"uint256"}],"type":"function"},
    {"constant":true,"inputs":[],"name":"decimals","outputs":[{"name":"","type":"uint8"}],"type":"function"},
    {"constant":true,"inputs":[],"name":"symbol","outputs":[{"name":"","type":"string"}],"type":"function"},
    {"constant":true,"inputs":[],"name":"name","outputs":[{"name":"","type":"string"}],"type":"function"}
]''')

class BlockchainClient:
    """Pharos链数据获取客户端"""

    def __init__(self, rpc_url: str):
        """
        初始化区块链客户端

        Args:
            rpc_url: Pharos RPC端点
        """
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        if not self.w3.is_connected():
            raise ConnectionError(f"无法连接到Pharos RPC: {rpc_url}")

    def get_native_balance(self, address: str) -> Dict:
        """
        获取原生代币余额

        Args:
            address: 钱包地址

        Returns:
            余额信息
        """
        try:
            balance_wei = self.w3.eth.get_balance(address)
            balance = self.w3.from_wei(balance_wei, 'ether')
            return {
                "address": address,
                "balance_wei": str(balance_wei),
                "balance": float(balance),
                "symbol": "PHAROS"  # Pharos原生代币符号，待确认
            }
        except Exception as e:
            return {"error": str(e)}

    def get_token_balance(self, address: str, token_address: str) -> Dict:
        """
        获取ERC20代币余额

        Args:
            address: 钱包地址
            token_address: 代币合约地址

        Returns:
            代币余额信息
        """
        try:
            contract = self.w3.eth.contract(
                address=self.w3.to_checksum_address(token_address),
                abi=ERC20_ABI
            )

            balance = contract.functions.balanceOf(
                self.w3.to_checksum_address(address)
            ).call()

            decimals = contract.functions.decimals().call()
            symbol = contract.functions.symbol().call()

            return {
                "address": address,
                "token": token_address,
                "symbol": symbol,
                "balance_wei": str(balance),
                "balance": balance / (10 ** decimals),
                "decimals": decimals
            }
        except Exception as e:
            return {"error": str(e)}

    def get_transaction_history(self, address: str, limit: int = 100) -> List[Dict]:
        """
        获取交易历史

        Args:
            address: 钱包地址
            limit: 返回数量限制

        Returns:
            交易历史列表
        """
        try:
            # 获取最新区块号
            latest_block = self.w3.eth.block_number

            # 扫描最近的区块查找交易
            transactions = []
            blocks_to_scan = min(1000, latest_block)  # 扫描最近1000个区块

            for block_num in range(max(0, latest_block - blocks_to_scan), latest_block + 1):
                block = self.w3.eth.get_block(block_num, full_transactions=True)

                for tx in block.transactions:
                    if (tx['from'].lower() == address.lower() or
                        (tx['to'] and tx['to'].lower() == address.lower())):
                        transactions.append({
                            "hash": tx['hash'].hex(),
                            "from": tx['from'],
                            "to": tx['to'],
                            "value": float(self.w3.from_wei(tx['value'], 'ether')),
                            "block": block_num,
                            "timestamp": block.timestamp
                        })

                        if len(transactions) >= limit:
                            return transactions

            return transactions
        except Exception as e:
            return [{"error": str(e)}]

    def get_portfolio(self, address: str) -> Dict:
        """
        获取完整投资组合

        Args:
            address: 钱包地址

        Returns:
            投资组合数据
        """
        # 常用代币地址（Pharos测试网，需要根据实际情况更新）
        common_tokens = {
            "USDT": "0x...",  # 待获取
            "USDC": "0x...",  # 待获取
            "WETH": "0x...",  # 待获取
        }

        portfolio = {
            "address": address,
            "native_balance": self.get_native_balance(address),
            "tokens": [],
            "total_value_usd": 0
        }

        # 获取各代币余额
        for symbol, token_address in common_tokens.items():
            if token_address != "0x...":
                token_balance = self.get_token_balance(address, token_address)
                if "error" not in token_balance:
                    portfolio["tokens"].append(token_balance)

        return portfolio

    def get_defi_positions(self, address: str) -> List[Dict]:
        """
        获取DeFi仓位（需要具体协议支持）

        Args:
            address: 钱包地址

        Returns:
            DeFi仓位列表
        """
        # TODO: 实现具体的DeFi协议仓位查询
        # 需要根据Pharos支持的DeFi协议来实现
        # 例如：DEX LP、借贷、质押等
        return []

    def get_token_price(self, token_address: str) -> float:
        """
        获取代币价格（需要价格预言机或API）

        Args:
            token_address: 代币地址

        Returns:
            价格（USD）
        """
        # TODO: 接入价格API或预言机
        # 可以使用DEX价格、CoinGecko API等
        return 0.0
