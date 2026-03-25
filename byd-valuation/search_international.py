#!/usr/bin/env python3
"""
BYD 国际数据源搜索工具
搜索国外金融网站获取最新数据
"""
import subprocess
import json

# 国际数据源搜索关键词配置
SEARCH_QUERIES = {
    'sales': [
        'BYD sales volume 2025 2026',
        'BYD delivery numbers Q4 2025',
        'BYD annual sales target 550万'
    ],
    'battery': [
        'BYD battery installed capacity 2025 GWh',
        'BYD Blade Battery production capacity',
        'BYD energy storage business growth'
    ],
    'market_share': [
        'BYD global EV market share 2025 vs Tesla',
        'BYD electric vehicle market leader',
        'China EV market share BYD 35%'
    ],
    'financial': [
        'BYD gross margin 2025 Q3 financial results',
        'BYD R&D spending investment 2025',
        'BYD profitability net profit 2025'
    ],
    'policy': [
        'China EV subsidy policy 2025 2026 extension',
        'EU tariffs BYD electric vehicles 17%',
        'US China EV trade war tariffs'
    ],
    'international': [
        'BYD Europe sales growth Germany UK',
        'BYD Brazil Thailand factory production',
        'BYD overseas export 2025 million vehicles'
    ]
}

def search_byd_international():
    """搜索 BYD 国际数据"""
    print("🔍 开始搜索 BYD 国际数据源...\n")
    
    results = {}
    
    for category, queries in SEARCH_QUERIES.items():
        print(f"📂 {category.upper()}")
        results[category] = []
        
        for query in queries[:2]:  # 每类搜索前2个关键词
            print(f"  🔎 {query}")
            try:
                # 这里使用 kimi_search 进行搜索
                # 实际调用时会通过工具完成
                results[category].append({
                    'query': query,
                    'status': 'pending',
                    'source': 'international'
                })
            except Exception as e:
                print(f"  ⚠️ 搜索失败: {e}")
        
        print()
    
    return results

def get_search_keywords():
    """获取所有搜索关键词（供外部调用）"""
    all_keywords = []
    for category, queries in SEARCH_QUERIES.items():
        all_keywords.extend(queries)
    return all_keywords

def print_search_plan():
    """打印搜索计划"""
    print("=" * 60)
    print("📋 BYD 国际数据源搜索计划")
    print("=" * 60)
    
    for category, queries in SEARCH_QUERIES.items():
        print(f"\n【{category}】")
        for i, query in enumerate(queries, 1):
            print(f"  {i}. {query}")
    
    print("\n" + "=" * 60)
    print("💡 建议使用 kimi_search 工具执行以上搜索")
    print("=" * 60)

if __name__ == "__main__":
    print_search_plan()
