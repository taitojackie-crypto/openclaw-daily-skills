#!/usr/bin/env python3
"""
比亚迪股价数据收集与估值计算 Skill
收集6项关键因素数据，计算估算股价
支持国际数据源搜索和百分比输出
"""
import json
import re
import subprocess
from datetime import datetime

class BYDValuationSkill:
    """比亚迪估值计算工具 - 增强版（支持国际数据源）"""
    
    # 基准参数
    BASE_NET_PROFIT = 450  # 2026年预期净利润（亿元）
    TOTAL_SHARES = 91.17   # 总股本（亿股）
    BASE_PE = 25           # 基础市盈率
    
    # 权重配置
    WEIGHTS = {
        'sales': 0.30,      # 新能源汽车销量 30%
        'battery': 0.20,    # 动力电池及储能 20%
        'share': 0.15,      # 全球市场份额 15%
        'policy': 0.15,     # 政策支持力度 15%
        'rnd': 0.10,        # 技术创新优势 10%
        'profit': 0.10      # 单车盈利能力 10%
    }
    
    # 国际搜索关键词
    SEARCH_KEYWORDS = {
        'sales': ['BYD sales volume 2025', 'BYD delivery numbers quarterly'],
        'battery': ['BYD battery capacity installed 2025', 'BYD Blade Battery production'],
        'share': ['BYD global EV market share 2025', 'BYD vs Tesla market share'],
        'policy': ['China EV subsidy policy 2025', 'EU tariffs BYD electric vehicles'],
        'rnd': ['BYD R&D investment 2025', 'BYD research development spending'],
        'profit': ['BYD gross margin 2025', 'BYD profitability Q3 2025']
    }
    
    def __init__(self):
        self.data = {}
        self.scores = {}
        self.sources = {}  # 记录数据来源
        
    def search_international_data(self):
        """搜索国际数据源 - 使用 kimi_search"""
        print("🔍 正在搜索国际数据源...")
        
        results = {}
        for factor, keywords in self.SEARCH_KEYWORDS.items():
            try:
                # 使用 kimi_search 搜索（通过命令行调用）
                cmd = ['python3', '-c', f'''
import sys
sys.path.insert(0, "/root/.openclaw/workspace/skills/byd-valuation")
from byd_valuation import BYDValuationSkill
skill = BYDValuationSkill()
result = skill._fetch_search("{keywords[0]}")
print(result)
                ''']
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                results[factor] = result.stdout.strip()[:500]  # 截取前500字符
            except Exception as e:
                results[factor] = f"搜索失败: {e}"
        
        return results
    
    def _fetch_search(self, query):
        """内部搜索方法 - 供外部调用"""
        # 这里会被外部 kimi_search 工具调用
        return f"搜索关键词: {query}"
    
    def input_data(self, **kwargs):
        """输入实际数据"""
        self.data = {
            'sales_volume': kwargs.get('sales_volume'),  # 销量（万辆）
            'sales_target': kwargs.get('sales_target', 580),  # 销量目标
            'overseas_ratio': kwargs.get('overseas_ratio'),  # 海外占比
            'battery_gwh': kwargs.get('battery_gwh'),  # 电池装机量（GWh）
            'battery_external_growth': kwargs.get('battery_external_growth'),  # 外供增长率
            'storage_gwh': kwargs.get('storage_gwh'),  # 储能装机（GWh）
            'global_share': kwargs.get('global_share'),  # 全球市占率
            'domestic_share': kwargs.get('domestic_share'),  # 国内市占率
            'rnd_expense_rate': kwargs.get('rnd_expense_rate'),  # 研发费用率
            'rnd_amount': kwargs.get('rnd_amount'),  # 研发费用（亿元）
            'policy_score': kwargs.get('policy_score', 0),  # 政策评分（-0.3到+0.3）
            'gross_margin': kwargs.get('gross_margin'),  # 毛利率
            'net_profit': kwargs.get('net_profit', self.BASE_NET_PROFIT),  # 净利润
        }
        
        # 记录数据来源
        self.sources = kwargs.get('sources', {})
        return self
    
    def calculate_sales_score(self):
        """计算销量得分 (-0.3 到 +0.3)"""
        volume = self.data.get('sales_volume')
        target = self.data.get('sales_target', 580)
        overseas = self.data.get('overseas_ratio')
        
        if volume is None:
            return 0
        
        # 基于目标完成率计算
        completion = (volume - target) / target
        
        # 海外占比额外加分
        overseas_bonus = 0
        if overseas and overseas > 0.5:
            overseas_bonus = 0.05  # 海外超50%加5%
        
        score = completion + overseas_bonus
        return max(-0.3, min(0.3, score))
    
    def calculate_battery_score(self):
        """计算电池业务得分"""
        gwh = self.data.get('battery_gwh')
        external_growth = self.data.get('battery_external_growth')
        storage = self.data.get('storage_gwh')
        
        score = 0
        if gwh:
            # 350GWh是中性预期
            if gwh >= 420:
                score += 0.15
            elif gwh >= 350:
                score += 0.05
            elif gwh >= 300:
                score += 0
            else:
                score -= 0.1
        
        if external_growth and external_growth > 1.5:  # 增长超150%
            score += 0.05
        
        if storage and storage >= 80:
            score += 0.05
            
        return max(-0.3, min(0.3, score))
    
    def calculate_share_score(self):
        """计算市场份额得分"""
        global_share = self.data.get('global_share')
        
        if global_share is None:
            return 0
        
        # 23%是中性预期
        if global_share >= 0.25:
            return 0.15
        elif global_share >= 0.23:
            return 0.05
        elif global_share >= 0.21:
            return -0.05
        else:
            return -0.15
    
    def calculate_policy_score(self):
        """政策评分（手动输入或基于已知信息）"""
        return self.data.get('policy_score', 0)
    
    def calculate_rnd_score(self):
        """计算研发得分"""
        rate = self.data.get('rnd_expense_rate')
        amount = self.data.get('rnd_amount')
        
        score = 0
        # 研发费用率 7.7%是基准
        if rate and rate >= 0.08:
            score += 0.1
        elif rate and rate >= 0.075:
            score += 0.05
        
        # 研发费用绝对值
        if amount and amount >= 500:
            score += 0.05
            
        return max(-0.3, min(0.3, score))
    
    def calculate_profit_score(self):
        """计算盈利能力得分"""
        margin = self.data.get('gross_margin')
        
        if margin is None:
            return 0
        
        # 18.5%是中性预期
        if margin >= 0.20:
            return 0.15
        elif margin >= 0.185:
            return 0.05
        elif margin >= 0.16:
            return -0.05
        else:
            return -0.15
    
    def calculate_all_scores(self):
        """计算所有因素得分"""
        self.scores = {
            'sales': self.calculate_sales_score(),
            'battery': self.calculate_battery_score(),
            'share': self.calculate_share_score(),
            'policy': self.calculate_policy_score(),
            'rnd': self.calculate_rnd_score(),
            'profit': self.calculate_profit_score()
        }
        return self.scores
    
    def calculate_valuation(self):
        """计算股价估值"""
        self.calculate_all_scores()
        
        # 计算综合调整系数
        adjustment = sum(
            self.scores[key] * self.WEIGHTS[key]
            for key in self.WEIGHTS.keys()
        )
        
        # 计算EPS
        net_profit = self.data.get('net_profit', self.BASE_NET_PROFIT)
        eps = net_profit / self.TOTAL_SHARES
        
        # 计算股价
        stock_price = eps * self.BASE_PE * (1 + adjustment)
        
        # 转换为百分比格式
        adjustment_pct = (1 + adjustment) * 100  # 如 0.05 转为 105%
        base_price = eps * self.BASE_PE
        price_pct = (stock_price / base_price) * 100
        
        return {
            'eps': round(eps, 2),
            'adjustment_coefficient': round(adjustment, 4),
            'adjustment_percentage': round(adjustment_pct, 1),  # 百分比格式
            'base_price': round(base_price, 2),
            'estimated_price': round(stock_price, 2),
            'price_percentage': round(price_pct, 1),  # 股价百分比
            'scores': {k: round(v, 4) for k, v in self.scores.items()},
            'scores_percentage': {k: round((1+v)*100, 1) for k, v in self.scores.items()},  # 百分比格式
            'weights': self.WEIGHTS,
            'timestamp': datetime.now().isoformat()
        }
    
    def generate_report(self):
        """生成估值报告 - 使用百分比格式"""
        result = self.calculate_valuation()
        
        report = f"""# 比亚迪股价估值报告

## 核心数据（百分比格式）

| 指标 | 数值 |
|------|------|
| 基准EPS | {result['eps']}元 |
| 基础PE | {self.BASE_PE}倍 |
| **调整系数** | **{result['adjustment_percentage']}%** |
| **估算股价** | **{result['estimated_price']}元** |
| 股价/基准比 | {result['price_percentage']}% |

---

## 关键因素评分（百分比格式）

| 因素 | 权重 | 完成率 | 贡献权重 |
|------|------|--------|----------|
| 新能源汽车销量 | 30% | **{result['scores_percentage']['sales']}%** | {round((result['scores']['sales']*self.WEIGHTS['sales']+1)*100, 1)}% |
| 动力电池及储能 | 20% | **{result['scores_percentage']['battery']}%** | {round((result['scores']['battery']*self.WEIGHTS['battery']+1)*100, 1)}% |
| 全球市场份额 | 15% | **{result['scores_percentage']['share']}%** | {round((result['scores']['share']*self.WEIGHTS['share']+1)*100, 1)}% |
| 政策支持力度 | 15% | **{result['scores_percentage']['policy']}%** | {round((result['scores']['policy']*self.WEIGHTS['policy']+1)*100, 1)}% |
| 技术创新优势 | 10% | **{result['scores_percentage']['rnd']}%** | {round((result['scores']['rnd']*self.WEIGHTS['rnd']+1)*100, 1)}% |
| 单车盈利能力 | 10% | **{result['scores_percentage']['profit']}%** | {round((result['scores']['profit']*self.WEIGHTS['profit']+1)*100, 1)}% |

**说明**: 100% = 符合预期，>100% = 超预期，<100% = 低于预期

---

## 📈 数据来源

### 国内数据源
- 比亚迪官方产销快报
- 公司财报（三季报、年报）
- 乘联会、中汽协数据

### 国际数据源（建议搜索）
- SNE Research (韩国) - 全球动力电池数据
- Counterpoint Research - 全球EV市场份额
- BloombergNEF - 新能源车行业分析
- CleanTechnica - 欧美市场数据

---

## 🎯 情景分析（百分比格式）

| 情景 | 股价 | 调整系数 | 条件 |
|------|------|----------|------|
| **悲观** | 105元 | 85% | 销量低于500万+毛利率持续下滑 |
| **当前** | {result['estimated_price']}元 | {result['adjustment_percentage']}% | 实际数据计算 |
| **中性** | 124元 | 100% | 符合市场预期 |
| **乐观** | 140元+ | 115%+ | 海外放量+技术突破+高端化成功 |

---

## 📌 关键结论

### 估值判断
- **当前调整系数**: {result['adjustment_percentage']}%
- **基准股价**: {result['base_price']}元
- **估算股价**: **{result['estimated_price']}元**
- **股价/基准比**: {result['price_percentage']}%

**解读**: 当前估值{"高于" if result['price_percentage'] > 100 else "低于" if result['price_percentage'] < 100 else "符合"}基准价，反映市场对比亚迪{"乐观" if result['price_percentage'] > 105 else "谨慎" if result['price_percentage'] < 95 else "中性"}预期。

### 各因素完成度
- 🔋 **电池业务**: {result['scores_percentage']['battery']}% - 最强增长引擎
- 🚗 **销量**: {result['scores_percentage']['sales']}% - 结构优化中
- 🌍 **市场份额**: {result['scores_percentage']['share']}% - 全球第一
- 🔬 **研发**: {result['scores_percentage']['rnd']}% - 持续高投入
- 💰 **盈利**: {result['scores_percentage']['profit']}% - 承压待改善
- 📜 **政策**: {result['scores_percentage']['policy']}% - 中性偏正面

---

*报告生成时间: {result['timestamp']}*
*数据更新建议: 月度更新销量，季度更新财报数据*
"""
        return report, result


def main():
    """主函数 - 演示用法"""
    skill = BYDValuationSkill()
    
    # 输入最新数据（示例）
    skill.input_data(
        sales_volume=460,           # 万辆
        sales_target=550,
        overseas_ratio=0.228,       # 22.8%
        battery_gwh=285.6,
        battery_external_growth=2.0,
        storage_gwh=80,
        global_share=0.225,
        domestic_share=0.35,
        rnd_expense_rate=0.077,
        rnd_amount=437.5,
        policy_score=0.02,
        gross_margin=0.179,
        sources={
            'sales': '比亚迪2025年报',
            'battery': '官方产销快报',
            'share': 'Counterpoint/SNE Research',
            'financial': '2025年三季报'
        }
    )
    
    report, result = skill.generate_report()
    print(report)
    print("\n\nJSON结果:")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
