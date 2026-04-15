# Apply4Job - CrewAI 多智能体自动求职系统

## 项目概述
基于 CrewAI Flow 的多 Agent 自动化求职系统，涵盖岗位搜索、简历优化、自动投递三大功能。

## 技术栈
- Python 3.11+
- CrewAI >= 0.80 (Flow + Crew + Tools)
- Pydantic v2 数据模型
- SQLite 投递追踪
- WeasyPrint / python-docx 简历渲染
- Selenium 表单自动化
- SerperDevTool 网页搜索

## 架构
- **顶层**: CrewAI Flow (`flow.py`) 管理全局状态和阶段路由
- **Crew 1 - SearchCrew**: JobSearcher + JDAnalyzer，负责多平台岗位搜索和 JD 解析
- **Crew 2 - ResumeCrew**: ResumeAnalyst + ResumeWriter + CoverLetterWriter，负责简历定制优化
- **Crew 3 - ApplyCrew**: ApplicationStrategist + Applicant，负责自动投递执行

## 项目结构
```
apply4job/
├── pyproject.toml
├── .env / .env.example
├── data/                    # 用户简历 YAML + 求职配置
├── output/                  # 生成的定制简历和求职信
├── db/                      # SQLite 投递追踪
└── src/apply4job/
    ├── main.py              # 入口
    ├── flow.py              # Flow 编排
    ├── models/              # Pydantic 数据模型 (Job, Resume, Application)
    ├── crews/               # 三个 Crew (search/resume/apply)
    ├── tools/               # 自定义工具
    └── utils/               # 渲染器、限速器
```

## 实施计划跟踪
详见 `/Users/jackywang/.claude/plans/crystalline-toasting-haven.md`

## 开发规范
- 每个 Crew 可独立测试 (单独 kickoff)
- 投递功能默认 dry_run=True
- 简历数据以 YAML 为 single source of truth
- 支持中英文双语简历
