# main.py

import yaml
from engine.orchestrator import MarketingOrchestrator

if __name__ == "__main__":
    # 加载配置
    with open("config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    # 创建调度器
    orchestrator = MarketingOrchestrator(config)

    # 启动流程
    user_input = "618大促要冲销量，目标GMV 1亿元"
    orchestrator.run(user_input)
