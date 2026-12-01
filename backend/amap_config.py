"""高德开放平台 Web 服务 API 配置。

Web 服务 Key 供后端 /api/amap/* 代理路由实时调用，
通过环境变量 AMAP_KEY 注入，不要把真实 Key 提交到代码仓库。

获取 Key：https://console.amap.com/ （创建「Web 服务」类型应用）
未配置 Key 时平台自动降级到本地离线数据，页面基本信息仍可正常展示。
"""

import os

AMAP_KEY = os.environ.get("AMAP_KEY", "")

# 关键词搜索接口
PLACE_TEXT_URL = "https://restapi.amap.com/v3/place/text"
