"""向 db/applications.db 写入一批测试数据 (jobs + applications)。"""

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "db" / "applications.db"

JOBS = [
    ("lkd_001", "高级 Python 后端工程师", "字节跳动", "https://www.linkedin.com/jobs/view/lkd_001",
     "负责后端微服务设计与开发，要求 5 年以上 Python 经验，熟悉 FastAPI / Django、Kafka、Redis。",
     "北京", "linkedin", "40K-70K·15薪", "fulltime", 0),
    ("lkd_002", "AI 应用工程师 (LLM)", "美团", "https://www.linkedin.com/jobs/view/lkd_002",
     "基于 LangChain / CrewAI 构建 Agent 应用，要求熟悉 Prompt Engineering、RAG、向量数据库。",
     "上海", "linkedin", "35K-60K", "fulltime", 1),
    ("idd_003", "全栈工程师 (Next.js + FastAPI)", "Shopee", "https://www.indeed.com/viewjob?jk=idd_003",
     "负责 SaaS 平台前后端开发，技术栈 Next.js 14、TypeScript、FastAPI、PostgreSQL。",
     "深圳", "indeed", "30K-55K·14薪", "fulltime", 0),
    ("lkd_004", "Machine Learning Engineer", "Shein", "https://www.linkedin.com/jobs/view/lkd_004",
     "推荐系统算法工程师，要求熟悉 PyTorch、特征工程、A/B 测试。",
     "广州", "linkedin", "40K-65K", "fulltime", 0),
    ("idd_005", "Senior Software Engineer (Remote)", "GitLab", "https://www.indeed.com/viewjob?jk=idd_005",
     "Remote-first 公司，负责 DevOps 平台后端，Ruby on Rails + Go。",
     "Remote", "indeed", "$140K-$180K", "fulltime", 1),
    ("zlp_006", "数据工程师", "拼多多", "https://www.zhipin.com/job_detail/zlp_006",
     "Spark / Flink 数据管道开发，要求熟悉数仓建模与实时计算。",
     "上海", "zhipin", "30K-50K·16薪", "fulltime", 0),
    ("lkd_007", "DevOps Engineer", "腾讯云", "https://www.linkedin.com/jobs/view/lkd_007",
     "Kubernetes 集群管理、CI/CD 流水线、SRE 实践。",
     "深圳", "linkedin", "35K-60K", "fulltime", 0),
    ("idd_008", "前端架构师", "小红书", "https://www.indeed.com/viewjob?jk=idd_008",
     "负责 React / Next.js 技术栈选型，性能优化，微前端架构。",
     "上海", "indeed", "45K-70K·15薪", "fulltime", 0),
]

# (job_id, status, days_ago, method, notes)
APPS = [
    ("lkd_001", "applied",   1,  "email",  "已通过 LinkedIn EasyApply 投递"),
    ("idd_003", "applied",   2,  "portal", "Shopee 官网投递"),
    ("zlp_006", "applied",   3,  "email",  "HR 已读未回复"),
    ("lkd_002", "interview", 5,  "email",  "一面通过，等待二面安排"),
    ("idd_008", "interview", 7,  "portal", "技术面 + HR 面 已完成"),
    ("lkd_004", "offer",     10, "email",  "Offer: 50K * 15薪，本周内答复"),
    ("lkd_007", "rejected",  8,  "email",  "技能不匹配 — 缺少 K8s 生产经验"),
    ("idd_005", "rejected",  12, "portal", "时区不符，对方需重叠 4h+"),
]


def main() -> None:
    now = datetime.now()
    conn = sqlite3.connect(str(DB_PATH))
    try:
        # jobs
        for j in JOBS:
            scraped = (now - timedelta(days=2)).isoformat(timespec="seconds")
            posted = (now - timedelta(days=5)).date().isoformat()
            conn.execute(
                """INSERT OR REPLACE INTO jobs
                   (job_id, title, company, url, jd_text, location, platform,
                    salary_range, job_type, is_remote, date_posted, scraped_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                (*j, posted, scraped),
            )

        # applications: per-status board_order
        order_counter: dict[str, int] = {}
        job_map = {j[0]: j for j in JOBS}
        for job_id, status, days_ago, method, notes in APPS:
            applied_at = (now - timedelta(days=days_ago)).isoformat(timespec="seconds")
            updated_at = (now - timedelta(days=max(0, days_ago - 1))).isoformat(timespec="seconds")
            order = order_counter.get(status, 0)
            order_counter[status] = order + 1
            j = job_map[job_id]
            conn.execute(
                """INSERT OR REPLACE INTO applications
                   (job_id, job_title, company, url, applied_at, method, status,
                    resume_path, cover_letter_path, notes, board_order, updated_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    job_id, j[1], j[2], j[3], applied_at, method, status,
                    f"output/resumes/{job_id}.pdf",
                    f"output/cover_letters/{job_id}.md",
                    notes, order, updated_at,
                ),
            )
        conn.commit()

        jobs_n = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
        apps_n = conn.execute("SELECT COUNT(*) FROM applications").fetchone()[0]
        by_status = dict(conn.execute(
            "SELECT status, COUNT(*) FROM applications GROUP BY status"
        ).fetchall())
        print(f"jobs: {jobs_n}, applications: {apps_n}")
        print(f"by status: {by_status}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
