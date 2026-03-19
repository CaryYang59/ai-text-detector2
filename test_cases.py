#!/usr/bin/env python3
"""3 product scenario examples for the naming generator"""
from namer import generate_names

SCENARIOS = [
    {
        "name": "场景一：团队任务管理",
        "description": "帮助团队管理和追踪项目任务，支持看板和甘特图",
        "brand_tone": "professional",
        "target_user": "企业员工",
    },
    {
        "name": "场景二：智能客服助手",
        "description": "基于知识库自动回答用户常见问题，减少人工客服压力",
        "brand_tone": "consumer",
        "target_user": "电商用户",
    },
    {
        "name": "场景三：数据可视化报表",
        "description": "将原始数据自动生成可视化报表，帮助业务决策",
        "brand_tone": "enterprise",
        "target_user": "业务分析师",
    },
]

def run_examples():
    for s in SCENARIOS:
        print(f"\n{'='*60}")
        print(f"[{s['name']}]")
        print(f"描述：{s['description']}")
        print(f"品牌调性：{s['brand_tone']} | 目标用户：{s['target_user']}")
        print(f"{'='*60}")
        results = generate_names(s["description"], s["brand_tone"], s["target_user"])
        for i, r in enumerate(results[:5], 1):  # show top 5
            print(f"#{i:02d} [{r['dimension']}] {r['name']:20s}  综合:{r['scores']['overall']}  "
                  f"{'✓发音' if r['feasibility']['pronounceable'] else '✗发音'}  "
                  f"{'✓记忆' if r['feasibility']['memorable'] else '✗记忆'}  "
                  f"{'✓商标' if r['feasibility']['trademark_safe'] else '⚠商标'}")

if __name__ == "__main__":
    run_examples()
    print("\n\n✅ 所有场景测试完成")
