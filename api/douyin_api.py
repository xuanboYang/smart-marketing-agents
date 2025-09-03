# integrations/douyin_api.py
import logging
import random
import time
from typing import Dict, Any

# 创建专属 logger
logger = logging.getLogger("Integration.DouyinAPI")


class DouyinAPI:
    def __init__(self, config):
        self.token = config['platforms']['douyin']['access_token']
        self.advertiser_id = config['platforms']['douyin']['advertiser_id']
        self.base_url = "https://business-api.tiktok.com/open_api/v1.3/"
        self._mock_mode = True  # 明确标记为模拟模式

        logger.info(f"DouyinAPI 初始化完成，广告主ID: {self.advertiser_id} (模拟模式)")

    def create_ad_campaign(self, campaign_data: dict) -> Dict[str, Any]:
        """
        模拟创建广告计划（不发起真实请求）
        :param campaign_data: 包含 objective, bid_strategy, daily_budget 等
        :return: 模拟的响应 JSON
        """
        campaign_name = campaign_data.get("campaign_name", "618大促")
        objective = campaign_data.get("objective", "CONVERSION")
        bid_strategy = campaign_data.get("bid_strategy", "oCPM")
        daily_budget = campaign_data.get("daily_budget", 50000)

        # ✅ 日志记录请求参数
        logger.info(
            f"【模拟】创建广告计划 | 名称: {campaign_name} | "
            f"目标: {objective} | 出价: {bid_strategy} | 预算: {daily_budget}元/天"
        )

        # ✅ 模拟网络延迟（更真实）
        time.sleep(0.1)

        # ✅ 90% 成功率，模拟偶尔失败
        if random.random() < 0.9:
            campaign_id = f"camp_{random.randint(100000, 999999)}"
            response = {
                "code": 0,
                "message": "OK",
                "data": {
                    "campaign_id": campaign_id,
                    "campaign_name": campaign_name
                }
            }
            logger.info(f"✅ 模拟创建成功 | campaign_id: {campaign_id}")
        else:
            # 模拟失败场景
            error_code = random.choice([4001, 4002, 5000])
            error_msg = {
                4001: "预算超出限额",
                4002: "广告主权限不足",
                5000: "系统繁忙"
            }[error_code]
            response = {
                "code": error_code,
                "message": error_msg,
                "data": {}
            }
            logger.warning(f"❌ 模拟创建失败 | 错误码: {error_code} | 原因: {error_msg}")

        return response
