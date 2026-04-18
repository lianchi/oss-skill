# oss-skill

把开源项目里的工程判断，整理成可复用的 Skill。

`oss-skill` 用来研究优秀开源作者、仓库和 maintainer 团队是如何做工程判断的，再把这些判断方式整理成可以复用的 Skill，供 Claude Code、Codex 这类 coding agent 使用。

## 它能做什么

- 读取代码、commit、PR、issue、release note 和设计文档
- 提炼一个项目或维护者如何做判断
- 生成可复用的 Skill，用于写代码、review、重构、API 设计、debug 和维护决策

默认产物目录大致如下：

```bash
skills/<target>-playbook/
├─ SKILL.md
├─ scripts/
└─ references/
   └─ research/
```

## 安装

```bash
npx skills add lianchi/oss-skill
```

然后在你的 Agent 里使用：

```bash
> 蒸馏 Vite 项目
> 蒸馏 vercel-labs 团队
> 按 React maintainer 标准 review 这个 patch
```

运行后，会在当前项目里生成 `skills/<target>-playbook`。把这个目录复制到你的 Agent skills 目录即可，例如 `~/.codex/skills/`。

## 什么时候用

适合的场景：

- 蒸馏某个作者、仓库或维护团队
- 用某个项目的标准来 review patch
- 学习成熟开源项目的工程习惯
- 把 maintainer 的判断方式整理成团队内部可复用的 Skill

不适合的场景：

- 单纯模仿人物口吻
- 与软件开发无关的话题
- 没有明确工程目标的问题

## 它怎么工作

1. 先确定蒸馏对象，或者先从问题出发再反推对象。
2. 用代码优先的方式做调研。
3. 按 6 个维度整理证据。
4. 把结论写成一个可执行的 Skill。

这 6 个调研维度是：

1. 架构
2. Commits 与 PR
3. Issue 与 Review
4. 文档、演讲与公开写作
5. 关键决策案例
6. 演化与谱系

最终生成的 Skill 要能落到真实开发工作里，比如：

- 新功能实现
- Bug 修复
- Patch Review
- 重构
- API 设计
- 性能优化

## 为什么做这个

AI 写代码越来越强，通用代码 agent 很擅长把方案做完整。

`oss-skill` 想增强的是另一层：把优秀开源作者和成熟仓库里反复被验证过的工程判断，整理成今天还能继续使用的 Skill。

## 致谢 `nuwa-skill`

`oss-skill` 在整体思路、结构组织和实现方式上，明确受到了 [`alchaincyf/nuwa-skill`](https://github.com/alchaincyf/nuwa-skill) 的启发，也直接复用了它的一些做法，比如 scripts 编写。

这里表达诚挚的感谢和敬意。`nuwa-skill` 把“蒸馏”这件事做成了一条真正可用的工作流，也让很多人第一次意识到：公开材料、工程痕迹和结构化提示，是可以被整理成可复用能力的。

只是两者的重点并不相同：

- `nuwa-skill` 更偏向人的思维框架和认知方式
- `oss-skill` 更偏向软件工程判断、代码评审、架构取舍和 maintainer 决策
