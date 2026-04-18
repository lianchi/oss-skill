#!/usr/bin/env python3
"""
合并研究结果，生成 Phase 1.5 调研 Review 检查点的启发式摘要表格。
扫描 references/research/ 目录下的 01-06 md 文件，提取每个维度的证据引用数量、
一手/二手标记词、关键发现。

用法:
    python3 merge_research.py <skill目录路径>

示例:
    python3 merge_research.py skills/linus-playbook

说明: 这是启发式摘要，不是严格的事实统计器。
输出: 打印 markdown 格式的摘要表格到 stdout
"""

import sys
import re
from pathlib import Path
from typing import Dict, List, Set

AGENTS = {
    '01-repos-architecture': '架构',
    '02-commits-and-prs': '变更',
    '03-issues-and-reviews': '评审',
    '04-docs-talks-writings': '文档',
    '05-decision-cases': '决策',
    '06-evolution-and-lineage': '演化',
}


def collect_evidence_refs(content: str) -> Set[str]:
    """收集URL、commit、PR/issue、本地文件等证据引用。"""
    evidence = set(re.findall(r'https?://[^\s\)]+', content))

    for value in re.findall(r'\b[a-f0-9]{7,40}\b', content, re.IGNORECASE):
        evidence.add(f"commit:{value.lower()}")
    for value in re.findall(r'\b(?:PR|pr|Issue|issue)\s*#\d+\b', content):
        evidence.add(value.lower())
    for value in re.findall(r'\b[\w.-]+/[\w.-]+#\d+\b', content):
        evidence.add(value.lower())
    for value in re.findall(r'`([^`\n]+(?:/[^`\n]+)+)`', content):
        evidence.add(f"path:{value}")

    return evidence


def count_sources(content: str) -> Dict[str, int]:
    """统计证据数量和一手/二手标记词。"""
    evidence = collect_evidence_refs(content)
    primary_markers = len(re.findall(r'一手|primary|作者本人|原文|原始|直接引用|本人提交|本人回复', content, re.IGNORECASE))
    secondary_markers = len(re.findall(r'二手|secondary|转述|总结|评论|分析|他人解读', content, re.IGNORECASE))

    return {
        'evidence_count': len(evidence),
        'primary_markers': primary_markers,
        'secondary_markers': secondary_markers,
    }


def extract_key_findings(content: str, max_items: int = 3) -> List[str]:
    """提取关键发现（取前几个二级标题或加粗项）"""
    # 尝试提取##标题
    headings = re.findall(r'^##\s+(.+)$', content, re.MULTILINE)
    if headings:
        return headings[:max_items]

    # fallback: 提取加粗项
    bolds = re.findall(r'\*\*(.+?)\*\*', content)
    if bolds:
        return bolds[:max_items]

    # fallback: 取前3个非空行
    lines = [l.strip() for l in content.split('\n') if l.strip() and not l.startswith('#')]
    return [l[:50] + '...' if len(l) > 50 else l for l in lines[:max_items]]


def find_contradictions(files: Dict[str, str]) -> List[str]:
    """启发式检测可能需要人工复查的矛盾提示词。"""
    contradictions = []
    # 检测「但是」「然而」「相反」「矛盾」「但仅在某仓库成立」等标记
    for name, content in files.items():
        matches = re.findall(r'(?:矛盾|相反|但实际上|然而.*?不同|争议|仅在某仓库成立|不可外推).{0,100}', content)
        for m in matches:
            contradictions.append(f"{AGENTS.get(name, name)}: {m[:80]}")
    return contradictions[:5]  # 最多5条


def main():
    if len(sys.argv) < 2:
        print("用法: python3 merge_research.py <skill目录路径>")
        sys.exit(1)

    skill_dir = Path(sys.argv[1])
    research_dir = skill_dir / 'references' / 'research'

    if not research_dir.exists():
        print(f"❌ 目录不存在: {research_dir}")
        sys.exit(1)

    files = {}
    rows = []
    total_sources = 0
    total_primary = 0
    total_secondary = 0
    missing = []

    for key, label in AGENTS.items():
        md_file = research_dir / f"{key}.md"
        if not md_file.exists():
            missing.append(label)
            rows.append(f"│ {label:<12} │ {'❌ 缺失':<8} │ {'—':<24} │")
            continue

        content = md_file.read_text(encoding='utf-8')
        files[key] = content
        stats = count_sources(content)
        findings = extract_key_findings(content)

        total_sources += stats['evidence_count']
        total_primary += stats['primary_markers']
        total_secondary += stats['secondary_markers']

        findings_str = ', '.join(findings) if findings else '—'
        if len(findings_str) > 40:
            findings_str = findings_str[:37] + '...'

        rows.append(f"│ {label:<12} │ {stats['evidence_count']:<8} │ {findings_str:<24} │")

    # 矛盾检测
    contradictions = find_contradictions(files)

    # 输出
    print("┌──────────────┬──────────┬──────────────────────────┐")
    print("│ 研究维度      │ 证据数量  │ 关键发现                  │")
    print("├──────────────┼──────────┼──────────────────────────┤")
    for row in rows:
        print(row)
    print("├──────────────┼──────────┼──────────────────────────┤")

    primary_ratio = f"{total_primary}/{total_primary + total_secondary}" if (total_primary + total_secondary) > 0 else "未标记"
    print(f"│ 总证据数      │ {total_sources:<8} │ 一手/二手标记: {primary_ratio:<11} │")

    if contradictions:
        print(f"│ 矛盾点        │ {len(contradictions)}处      │ {contradictions[0][:24]:<24} │")
    else:
        print(f"│ 矛盾点        │ 0处      │ {'—':<24} │")

    if missing:
        print(f"│ 信息不足维度   │ {len(missing)}个      │ {', '.join(missing):<24} │")
    else:
        print(f"│ 信息不足维度   │ 无       │ {'—':<24} │")

    print("└──────────────┴──────────┴──────────────────────────┘")

    # 总结
    if total_sources < 10:
        print("\n⚠️ 总证据数 <10，建议降低期望或补充调研")
    if missing:
        print(f"\n⚠️ 缺失维度: {', '.join(missing)}，建议补充或在诚实边界中标注")


if __name__ == '__main__':
    main()
