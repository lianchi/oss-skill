#!/usr/bin/env python3
"""
自动检查生成的SKILL.md是否通过Phase 4质量标准。
对照通过标准表格逐项检查，输出通过/不通过和具体原因。

用法:
    python3 quality_check.py <SKILL.md路径>

示例:
    python3 quality_check.py skills/linus-playbook/SKILL.md
"""

import re
import sys
from pathlib import Path
from typing import Callable, List, Optional, Tuple


DIMENSION_SECTION_PATTERNS = [
    r'^##\s+[^\n]*核心判断维度[^\n]*\n(.*?)(?=^##\s|\Z)',
    r'^##\s+[^\n]*维护共识[^\n]*\n(.*?)(?=^##\s|\Z)',
    r'^##\s+[^\n]*核心工程原则[^\n]*\n(.*?)(?=^##\s|\Z)',
]


def get_section(content: str, patterns: List[str]) -> Optional[str]:
    """按候选标题提取 section 文本"""
    for pattern in patterns:
        match = re.search(pattern, content, re.DOTALL | re.IGNORECASE | re.MULTILINE)
        if match:
            return match.group(1)
    return None


def check_core_dimensions(content: str) -> Tuple[bool, str]:
    """检查核心判断维度/维护共识数量（3-5个）"""
    section = get_section(content, DIMENSION_SECTION_PATTERNS)
    if not section:
        return False, '未检测到核心判断维度/维护共识 section'

    count = len(re.findall(r'^###\s+', section, re.MULTILINE))
    passed = 3 <= count <= 5
    return passed, f"{count}个判断维度/共识 {'✅' if passed else '❌ (应为3-5个)'}"


def check_limitations(content: str) -> Tuple[bool, str]:
    """检查判断维度的局限或失效条件"""
    section = get_section(content, DIMENSION_SECTION_PATTERNS)
    if not section:
        return False, '未检测到核心判断维度/维护共识 section'

    limitation_markers = len(re.findall(r'局限|失效|不适用|盲区', section, re.IGNORECASE))
    passed = limitation_markers >= 3
    return passed, f"判断维度局限标记: {limitation_markers}处 {'✅' if passed else '❌ (应≥3处)'}"


def check_code_review_features(content: str) -> Tuple[bool, str]:
    """检查代码/评审特征是否存在"""
    has_code = bool(re.search(r'##\s+.*代码特征', content, re.IGNORECASE))
    has_review = bool(re.search(r'##\s+.*评审特征', content, re.IGNORECASE))
    passed = has_code and has_review
    detail = []
    if has_code:
        detail.append('代码特征')
    if has_review:
        detail.append('评审特征')
    joined = ' + '.join(detail) if detail else '均缺失'
    return passed, f"{joined} {'✅' if passed else '❌'}"


def check_change_features(content: str) -> Tuple[bool, str]:
    """检查变更特征是否存在"""
    has_change = bool(re.search(r'##\s+.*变更特征', content, re.IGNORECASE))
    return has_change, f"变更特征 {'✅' if has_change else '❌'}"


def check_task_mapping(content: str) -> Tuple[bool, str]:
    """检查开发任务映射是否存在且覆盖主要任务类型"""
    section = get_section(content, [r'^##\s+[^\n]*开发任务映射[^\n]*\n(.*?)(?=^##\s|\Z)'])
    if not section:
        return False, '❌ 未找到开发任务映射 section'

    task_keywords = [
        '新功能',
        'Bug',
        'Debug',
        'Patch Review',
        'Code Review',
        '重构',
        'API',
        '架构设计',
        '性能优化',
    ]
    covered = sum(1 for keyword in task_keywords if re.search(re.escape(keyword), section, re.IGNORECASE))
    has_action_markers = all(
        re.search(marker, section)
        for marker in ['先读什么', '先问什么', '倾向怎么改', '如何验证', '何时会拒绝']
    )
    passed = covered >= 4 and has_action_markers
    return passed, f"任务映射命中: {covered}项 {'✅' if passed else '❌ (应≥4项且含先读/先问/改法/验证/拒绝)'}"


def check_antipatterns(content: str) -> Tuple[bool, str]:
    """检查反模式数量"""
    section = get_section(content, [r'^##\s+[^\n]*反模式[^\n]*\n(.*?)(?=^##\s|\Z)'])
    if not section:
        return False, '❌ 未找到反模式 section'

    items = re.findall(r'^\s*[-*]\s+', section, re.MULTILINE)
    count = len(items)
    passed = count >= 3
    return passed, f"反模式: {count}条 {'✅' if passed else '❌ (应≥3条)'}"


def check_honest_boundary(content: str) -> Tuple[bool, str]:
    """检查诚实边界（至少3条）"""
    boundary_text = get_section(content, [r'^(?:##\s+[^\n]*诚实边界[^\n]*|##\s+[^\n]*Honest Boundary[^\n]*)\n(.*?)(?=^##\s|\Z)'])
    if not boundary_text:
        return False, '❌ 未找到诚实边界section'

    items = re.findall(r'^\s*[-*]\s+', boundary_text, re.MULTILINE)
    count = len(items)
    passed = count >= 3
    return passed, f"诚实边界: {count}条 {'✅' if passed else '❌ (应≥3条)'}"


def check_decision_heuristics(content: str) -> Tuple[bool, str]:
    """检查决策启发式是否存在且有案例支撑"""
    section = get_section(content, [r'^##\s+[^\n]*决策启发式[^\n]*\n(.*?)(?=^##\s|\Z)'])
    if not section:
        return False, '❌ 未找到决策启发式 section'

    items = re.findall(r'^\s*\d+\.\s+|^\s*[-*]\s+\*\*', section, re.MULTILINE)
    count = len(items)
    has_cases = bool(re.search(r'案例|真实|实例|场景', section))
    passed = count >= 5 and has_cases
    return passed, f"决策启发式: {count}条 {'✅' if passed else '❌ (应≥5条且有案例)'}"


def check_evolution(content: str) -> Tuple[bool, str]:
    """检查演化与谱系是否存在"""
    section = get_section(content, [r'^##\s+[^\n]*演化[^\n]*\n(.*?)(?=^##\s|\Z)'])
    if not section:
        return False, '❌ 未找到演化与谱系 section'

    markers = len(re.findall(r'受.*影响|影响了|早期|修正|稳定|形成|转向', section))
    passed = markers >= 2
    return passed, f"演化与谱系: {markers}个标记 {'✅' if passed else '❌ (应≥2个标记)'}"


def check_agentic_protocol(content: str) -> Tuple[bool, str]:
    """检查编码任务工作流是否完整"""
    section = get_section(content, [r'^##\s+[^\n]*Agentic Protocol[^\n]*\n(.*?)(?=^##\s|\Z)'])
    if not section:
        return False, '❌ 未找到编码任务工作流'

    step_count = len(re.findall(r'^###\s+Step\s+\d', section, re.MULTILINE))
    has_output = bool(re.search(r'最小可行改法|测试与验证|关键约束', section))
    passed = step_count >= 4 and has_output
    return passed, f"工作流 {step_count} 步 {'✅' if passed else '❌ (应≥4步且含输出结构)'}"


def check_primary_sources(content: str) -> Tuple[bool, str]:
    """检查一手来源占比"""
    source_section = re.search(
        r'^(?:##\s+[^\n]*来源[^\n]*|##\s+[^\n]*Source[^\n]*|##\s+[^\n]*Reference[^\n]*)\n(.*?)(?=^##\s|\Z)',
        content,
        re.DOTALL | re.IGNORECASE | re.MULTILINE,
    )
    if not source_section:
        return True, '未找到来源section（跳过检查）'

    source_text = source_section.group(1)

    primary_block = get_section(
        source_text,
        [r'^(?:###\s+[^\n]*一手来源[^\n]*|###\s+[^\n]*Primary[^\n]*)\n(.*?)(?=^###\s|\Z)'],
    )
    secondary_block = get_section(
        source_text,
        [r'^(?:###\s+[^\n]*二手来源[^\n]*|###\s+[^\n]*Secondary[^\n]*)\n(.*?)(?=^###\s|\Z)'],
    )

    if primary_block or secondary_block:
        primary = len(re.findall(r'^\s*[-*]\s+', primary_block or '', re.MULTILINE))
        secondary = len(re.findall(r'^\s*[-*]\s+', secondary_block or '', re.MULTILINE))
    else:
        primary = len(re.findall(r'一手|primary|作者直接产出|原始|本人提交|本人回复', source_text, re.IGNORECASE))
        secondary = len(re.findall(r'二手|secondary|转述|评论|他人分析', source_text, re.IGNORECASE))

    total = primary + secondary
    if total == 0:
        return True, '未标记来源类型（跳过检查）'

    ratio = primary / total
    passed = ratio > 0.5
    return passed, f"一手来源占比: {primary}/{total} ({ratio:.0%}) {'✅' if passed else '❌ (应>50%)'}"


def main():
    if len(sys.argv) < 2:
        print('用法: python3 quality_check.py <SKILL.md路径>')
        sys.exit(1)

    skill_path = Path(sys.argv[1])
    if not skill_path.exists():
        print(f'❌ 文件不存在: {skill_path}')
        sys.exit(1)

    content = skill_path.read_text(encoding='utf-8')

    checks: List[Tuple[str, Callable[[str], Tuple[bool, str]]]] = [
        ('判断维度数量', check_core_dimensions),
        ('判断维度局限性', check_limitations),
        ('决策启发式', check_decision_heuristics),
        ('代码/评审特征', check_code_review_features),
        ('变更特征', check_change_features),
        ('开发任务映射', check_task_mapping),
        ('反模式', check_antipatterns),
        ('演化与谱系', check_evolution),
        ('诚实边界', check_honest_boundary),
        ('编码任务工作流', check_agentic_protocol),
        ('一手来源占比', check_primary_sources),
    ]

    print(f'质量检查: {skill_path.name}')
    print('=' * 50)

    passed_count = 0
    total = len(checks)

    for name, check_fn in checks:
        passed, detail = check_fn(content)
        status = '✅ PASS' if passed else '❌ FAIL'
        print(f'  {name:<12} {status}  {detail}')
        if passed:
            passed_count += 1

    print('=' * 50)
    print(f'结果: {passed_count}/{total} 通过')

    if passed_count == total:
        print('🎉 全部通过，可以交付')
    elif passed_count >= total - 1:
        print('⚠️ 基本通过，建议修复不通过项后交付')
    else:
        print('❌ 多项不通过，建议回到Phase 2迭代')

    sys.exit(0 if passed_count == total else 1)


if __name__ == '__main__':
    main()
