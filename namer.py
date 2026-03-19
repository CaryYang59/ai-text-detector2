#!/usr/bin/env python3
"""
Product Feature Naming Generator
Zero dependency, pure Python stdlib
"""

import json
import sys
import re
from typing import Optional

# ──────────────────────────────────────────────
# Naming knowledge base
# ──────────────────────────────────────────────

DIRECT_TEMPLATES = [
    "{verb}{noun}",
    "Smart{noun}",
    "Quick{noun}",
    "Auto{noun}",
    "{noun}Hub",
    "{noun}Center",
    "{noun}Suite",
    "Pro{noun}",
    "{noun}Plus",
    "One{noun}",
]

METAPHOR_TEMPLATES = [
    "Compass",   # navigation metaphor
    "Lighthouse",
    "Blueprint",
    "Mosaic",
    "Pulse",
    "Echo",
    "Prism",
    "Catalyst",
    "Orbit",
    "Nexus",
]

EMOTION_TEMPLATES = [
    "Delight{noun}",
    "{noun}Joy",
    "Harmony{noun}",
    "Clarity{noun}",
    "{noun}Ease",
    "Wonder{noun}",
    "Zen{noun}",
    "{noun}Flow",
    "Spark{noun}",
    "Glow{noun}",
]

ACTION_TEMPLATES = [
    "Launch{noun}",
    "Build{noun}",
    "Boost{noun}",
    "Track{noun}",
    "Sync{noun}",
    "Connect{noun}",
    "Explore{noun}",
    "Shape{noun}",
    "Power{noun}",
    "Drive{noun}",
]

BRAND_TONE_WORDS = {
    "professional": ["Pro", "Suite", "Hub", "Center", "Core"],
    "playful":      ["Spark", "Glow", "Pop", "Zoom", "Snap"],
    "minimal":      ["One", "Pure", "Clear", "Lite", "Simple"],
    "enterprise":   ["Enterprise", "360", "Command", "Control", "Insight"],
    "consumer":     ["Easy", "Smart", "Quick", "My", "Go"],
}

# ──────────────────────────────────────────────
# Scoring
# ──────────────────────────────────────────────

def score_name(name: str) -> dict:
    scores = {}

    # Memorability: shorter = better, 5-12 chars is sweet spot
    l = len(name)
    if 5 <= l <= 8:
        scores["memorability"] = 9
    elif l <= 12:
        scores["memorability"] = 7
    elif l <= 16:
        scores["memorability"] = 5
    else:
        scores["memorability"] = 3

    # Pronounceability: penalize consecutive consonants
    vowels = sum(1 for c in name.lower() if c in "aeiou")
    consonant_clusters = len(re.findall(r'[bcdfghjklmnpqrstvwxyz]{3,}', name.lower()))
    if vowels >= len(name) * 0.3 and consonant_clusters == 0:
        scores["pronounceability"] = 9
    elif consonant_clusters <= 1:
        scores["pronounceability"] = 7
    else:
        scores["pronounceability"] = 4

    # Trademark potential: generic words score low
    generic_words = {"hub", "center", "suite", "pro", "plus", "app", "tool", "system"}
    if name.lower() in generic_words:
        scores["trademark_potential"] = 2
    elif any(g in name.lower() for g in generic_words):
        scores["trademark_potential"] = 5
    else:
        scores["trademark_potential"] = 8

    # Brand fit: check if name sounds modern
    modern_endings = ("ify", "io", "ly", "ai", "hub", "flow", "sync")
    if name.lower().endswith(modern_endings):
        scores["brand_fit"] = 9
    elif name[0].isupper():
        scores["brand_fit"] = 7
    else:
        scores["brand_fit"] = 5

    scores["overall"] = round(sum(scores.values()) / len(scores), 1)
    return scores


# ──────────────────────────────────────────────
# Name generation
# ──────────────────────────────────────────────

def extract_keywords(description: str) -> tuple[str, str]:
    """Extract a primary noun and verb from description."""
    # Chinese domain keyword mapping to English nouns
    zh_noun_map = {
        "任务": "Task", "项目": "Project", "团队": "Team", "看板": "Board",
        "数据": "Data", "报表": "Report", "图表": "Chart", "分析": "Insight",
        "客服": "Support", "助手": "Assist", "知识库": "Knowledge", "问题": "Query",
        "用户": "User", "文档": "Doc", "代码": "Code", "搜索": "Search",
        "消息": "Message", "通知": "Notice", "日历": "Calendar", "会议": "Meeting",
        "命名": "Name", "产品": "Product", "功能": "Feature", "工具": "Tool",
        "评估": "Eval", "方案": "Plan", "需求": "Spec", "设计": "Design",
        "内容": "Content", "审核": "Review", "发布": "Launch", "监控": "Monitor",
    }
    zh_verb_map = {
        "管理": "Manage", "追踪": "Track", "创建": "Build", "生成": "Generate",
        "分析": "Analyze", "自动": "Auto", "同步": "Sync", "连接": "Connect",
        "搜索": "Search", "发现": "Explore", "优化": "Boost", "整合": "Merge",
    }

    noun = None
    verb = None

    # Check Chinese keywords first
    for zh, en in zh_noun_map.items():
        if zh in description and noun is None:
            noun = en
    for zh, en in zh_verb_map.items():
        if zh in description and verb is None:
            verb = en

    if noun and verb:
        return noun, verb

    # Fall back to English keyword extraction
    words = description.split()
    nouns = []
    verbs = []
    verb_indicators = {"manage", "track", "create", "build", "share", "connect",
                       "sync", "analyze", "monitor", "schedule", "organize",
                       "automate", "generate", "discover", "explore"}
    noun_stops = {"the", "a", "an", "for", "of", "and", "or", "to", "in", "on",
                  "with", "is", "are", "that", "this", "your", "our"}
    for w in words:
        clean = re.sub(r'[^a-zA-Z]', '', w).lower()
        if clean in verb_indicators:
            verbs.append(clean.capitalize())
        elif len(clean) > 3 and clean not in noun_stops:
            nouns.append(clean.capitalize())

    noun = noun or (nouns[0] if nouns else "Feature")
    verb = verb or (verbs[0] if verbs else "Smart")
    return noun, verb


def generate_names(
    description: str,
    brand_tone: Optional[str] = None,
    target_user: Optional[str] = None
) -> list[dict]:
    """Generate 10 naming candidates across 4 dimensions."""
    noun, verb = extract_keywords(description)

    # Adjust based on brand tone
    tone_prefix = ""
    if brand_tone:
        tone_lower = brand_tone.lower()
        for tone, words in BRAND_TONE_WORDS.items():
            if tone in tone_lower or any(tone in tone_lower for tone in [tone]):
                tone_prefix = words[0]
                break

    candidates = []

    # 1. Direct (2-3 names)
    direct_names = [
        f"Smart{noun}",
        f"Quick{noun}",
        f"{noun}Hub",
    ]
    for n in direct_names:
        candidates.append({
            "name": n,
            "dimension": "直白型",
            "rationale": f"直接表达\"{description[:20]}...\"的核心功能，用户一眼理解，适合功能介绍文案和帮助文档。",
        })

    # 2. Metaphor (2-3 names)
    import hashlib
    hash_int = int(hashlib.md5(description.encode()).hexdigest(), 16)
    metaphors = ["Compass", "Lighthouse", "Blueprint", "Nexus", "Prism"]
    for i, m in enumerate(metaphors[:3]):
        candidates.append({
            "name": f"{noun}{m}" if i == 0 else m,
            "dimension": "隐喻型",
            "rationale": f"用「{m}」隐喻功能特质——引导、指明方向或连接，给用户留下想象空间，适合品牌故事叙述。",
        })

    # 3. Emotional (2 names)
    emotion_names = [f"{noun}Flow", f"Clarity{noun}"]
    for n in emotion_names:
        candidates.append({
            "name": n,
            "dimension": "情感型",
            "rationale": f"传递使用后的愉悦感受（流畅/清晰），面向{target_user or '普通用户'}时能降低心理门槛，强化产品好感。",
        })

    # 4. Action/Verb (2-3 names)
    action_names = [
        f"{verb}{noun}",
        f"Go{noun}",
        f"{noun}Sync" if "sync" in description.lower() else f"Build{noun}",
    ]
    for n in action_names[:2]:
        candidates.append({
            "name": n,
            "dimension": "动词型",
            "rationale": f"以动词开头强调行动感，适合按钮文案和CTA场景，让用户感受到产品的主动助力。",
        })

    # Apply brand tone prefix if available
    if tone_prefix:
        candidates[0]["name"] = f"{tone_prefix}{noun}"
        candidates[0]["rationale"] += f"（品牌调性「{brand_tone}」加成：前缀「{tone_prefix}」强化品牌一致性）"

    # Score all candidates
    for c in candidates:
        c["scores"] = score_name(c["name"])
        c["feasibility"] = {
            "pronounceable": c["scores"]["pronounceability"] >= 7,
            "memorable": c["scores"]["memorability"] >= 7,
            "trademark_safe": c["scores"]["trademark_potential"] >= 7,
        }

    # Sort by overall score, return top 10
    candidates.sort(key=lambda x: x["scores"]["overall"], reverse=True)
    return candidates[:10]


# ──────────────────────────────────────────────
# CLI interface
# ──────────────────────────────────────────────

def print_results(results: list[dict], description: str):
    print(f"\n{'='*60}")
    print(f"功能描述: {description}")
    print(f"生成了 {len(results)} 个命名方案")
    print(f"{'='*60}\n")

    for i, r in enumerate(results, 1):
        scores = r["scores"]
        feasibility = r["feasibility"]
        feas_str = " | ".join([
            "✓ 易发音" if feasibility["pronounceable"] else "✗ 发音难",
            "✓ 易记忆" if feasibility["memorable"] else "✗ 难记忆",
            "✓ 可注册" if feasibility["trademark_safe"] else "✗ 注册风险",
        ])
        print(f"#{i:02d} [{r['dimension']}] {r['name']}")
        print(f"     理由: {r['rationale']}")
        print(f"     评分: 记忆力={scores['memorability']} | 可发音={scores['pronounceability']} | 商标={scores['trademark_potential']} | 品牌契合={scores['brand_fit']} | 综合={scores['overall']}")
        print(f"     可行性: {feas_str}")
        print()


def main():
    if len(sys.argv) < 2:
        print("用法: python namer.py <功能描述> [品牌调性] [目标用户]")
        print("示例: python namer.py '帮助团队管理和追踪项目任务' 'professional' '企业用户'")
        sys.exit(0)

    description = sys.argv[1]
    brand_tone = sys.argv[2] if len(sys.argv) > 2 else None
    target_user = sys.argv[3] if len(sys.argv) > 3 else None

    results = generate_names(description, brand_tone, target_user)
    print_results(results, description)

    # Also output JSON
    output = {
        "input": {"description": description, "brand_tone": brand_tone, "target_user": target_user},
        "results": results
    }
    with open("/tmp/namer_output.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"JSON结果已保存到 /tmp/namer_output.json")


if __name__ == "__main__":
    main()
