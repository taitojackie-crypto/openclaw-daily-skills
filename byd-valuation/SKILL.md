---
name: byd-valuation
description: 比亚迪股价估值计算工具，收集6项关键因素数据（销量、电池、市场份额、政策、研发、盈利），支持国际数据源搜索，输出百分比格式估值报告
---

# BYD Valuation Skill

基于市盈率动态调整模型，输入比亚迪6项关键因素实际数据，计算估算股价。

## 新特性

✅ **国际数据源搜索** - 支持搜索国外金融网站获取最新数据  
✅ **百分比格式输出** - 所有调整系数和完成率以百分比形式展示（如 105% 而非 +5%）  
✅ **多源数据整合** - 结合国内外数据源提高估算准确性

## 关键因素与权重

| 因素 | 权重 | 数据来源 | 国际数据源 |
|------|------|----------|------------|
| 新能源汽车销量 | 30% | 比亚迪月度产销快报 | Bloomberg, Automotive News |
| 动力电池及储能 | 20% | SNE Research、创新联盟 | SNE Research (韩国), BloombergNEF |
| 全球市场份额 | 15% | CleanTechnica、乘联会 | Counterpoint Research, EV-Volumes |
| 政策支持力度 | 15% | 工信部、财政部公告 | Reuters, Bloomberg |
| 技术创新优势 | 10% | 财报研发费用 | Company filings, Patent data |
| 单车盈利能力 | 10% | 财报毛利率 | Financial reports, Analyst reports |

## 输出格式（百分比形式）

```
调整系数: 97.9%  (而非 -2.1%)
销量完成率: 94.5% (而非 -5.5%)
电池完成率: 110%  (而非 +10%)
```

## 使用方法

### 基础用法

```python
from byd_valuation import BYDValuationSkill

skill = BYDValuationSkill()
skill.input_data(
    sales_volume=460,           # 销量（万辆）
    battery_gwh=360,            # 电池装机（GWh）
    global_share=0.235,         # 全球市占率
    policy_score=0.05,          # 政策评分
    rnd_expense_rate=0.078,     # 研发费用率
    gross_margin=0.19           # 毛利率
)

report, result = skill.generate_report()
print(f"估算股价: {result['estimated_price']}元")
print(f"调整系数: {result['adjustment_percentage']}%")  # 百分比格式
```

### 查看国际搜索关键词

```python
from search_international import print_search_plan, get_search_keywords

# 打印搜索计划
print_search_plan()

# 获取所有关键词
keywords = get_search_keywords()
```

### 搜索国际数据

```bash
# 查看建议搜索的关键词
python3 /skills/byd-valuation/search_international.py

# 使用 kimi_search 搜索（示例）
kimi_search "BYD global EV market share 2025"
kimi_search "BYD battery installed capacity 2025 GWh"
kimi_search "BYD gross margin Q3 2025"
```

## 基准参数

- 2026年预期净利润：450亿元
- 总股本：91.17亿股
- 基准EPS：4.94元
- 基础PE：25倍
- 基准股价：124元

## 评分标准（百分比格式）

| 情景 | 百分比范围 | 判定标准 |
|------|------------|----------|
| 显著超预期 | 120-130% | 超市场预期20%+ |
| 超预期 | 110-120% | 超市场预期10-20% |
| 符合预期 | 95-105% | 市场预期±5%内 |
| 低于预期 | 80-90% | 低于预期10-20% |
| 显著低于预期 | 70-80% | 低于预期20%+ |

## 报告输出示例

```
## 核心数据（百分比格式）

| 指标 | 数值 |
|------|------|
| 基准EPS | 4.94元 |
| 基础PE | 25倍 |
| 调整系数 | 97.9% |
| 估算股价 | 121元 |

## 关键因素评分（百分比格式）

| 因素 | 权重 | 完成率 |
|------|------|--------|
| 新能源汽车销量 | 30% | 94.5% |
| 动力电池及储能 | 20% | 110% |
| ... | ... | ... |
```

## 国际数据源推荐

1. **SNE Research** (韩国) - 全球动力电池数据权威
2. **Counterpoint Research** - 全球智能手机和EV市场
3. **BloombergNEF** - 新能源行业分析
4. **CleanTechnica** - 欧美电动车市场数据
5. **EV-Volumes** - 全球电动车销量统计
6. **CPCA (乘联会)** - 中国市场数据

## 更新频率建议

- **销量数据**: 月度更新（关注月初产销快报）
- **电池装机**: 月度更新（SNE Research月度报告）
- **市场份额**: 季度更新
- **财务数据**: 季度更新（财报发布后）
- **政策动态**: 事件驱动更新
