# 论文收集网站 - 使用说明

## 系统概述

这是一个自动化的论文收集系统，每日从 arXiv 收集 AI 和 3DCG 相关的论文。

### 核心功能

1. **自动收集**: 按论文的实际发表日期组织
2. **日期导航**: 通过日历浏览不同日期的论文
3. **智能过滤**: 只显示有论文的日期（高亮显示）
4. **瀑布流布局**: 响应式网格布局展示论文

## 论文收集机制

### 重要说明

系统保存的是**论文的实际发表日期**（published_date），而不是收集日期。这意味着：

- 如果今天运行收集脚本，会获取最近发表的论文
- 这些论文会被按照它们在 arXiv 上的实际发表日期进行组织
- 例如：1月5日运行的脚本可能会收集到1月4日、1月3日发表的论文

### 收集脚本

#### 1. collect_papers_daily.py（推荐）

按日期收集论文：

```bash
# 收集最近 7 天的论文
python3 collect_papers_daily.py

# 收集特定日期的论文
python3 collect_papers_daily.py 2026-01-05
```

#### 2. collect_by_date.py

批量获取最新论文并按发表日期组织：

```bash
python3 collect_by_date.py
```

#### 3. collect_recent_papers.py

简单获取最新的 100 篇论文：

```bash
python3 collect_recent_papers.py
```

## 数据结构

### 数据库表

**papers 表**:
- `published_date`: 论文在 arXiv 上的实际发表日期
- `collected_at`: 系统收集该论文的时间
- `arxiv_id`: arXiv ID（唯一标识）
- `title`, `authors`, `abstract`: 论文基本信息
- `categories`: 论文分类（cs.AI, cs.LG, cs.CV 等）

**collection_logs 表**:
- `collection_date`: 论文发表日期（对应 published_date）
- `status`: 收集状态
- `papers_collected`: 该日期收集到的论文数量

### 查询逻辑

1. **获取最新论文**: 按发表日期降序排列，返回最新的论文
2. **按日期查询**: 返回特定发表日期的所有论文
3. **可用日期**: 返回有论文的日期列表

## 前端使用

### 主页 (http://localhost:3000)

- 显示最新的论文（按发表日期排序）
- 默认显示最近发表的 20 篇论文
- 点击 "Load More" 加载更多

### 日历导航

右侧日历组件：
- 🟢 绿色高亮 = 有论文的日期（可点击）
- ⚪ 普通显示 = 无论文的日期
- 点击有论文的日期跳转到该日期的论文列表

### 日期页面 (http://localhost:3000/date/YYYY-MM-DD)

显示特定发表日期的所有论文：
- 页面标题显示日期
- 显示该日期的论文总数
- 如果没有论文，提示用户选择其他日期

## API 端点

### 获取最新论文
```bash
GET /api/papers/latest?skip=0&limit=20
```

### 按日期获取论文
```bash
GET /api/papers/?paper_date=2026-01-05&skip=0&limit=20
```

### 获取可用日期
```bash
GET /api/dates/?limit=30
```

### 获取日期范围
```bash
GET /api/dates/range
```

### 搜索论文
```bash
GET /api/papers/search/results?query=neural+networks&skip=0&limit=20
```

## 定时任务设置

### 使用 cron（Linux/Mac）

编辑 crontab:
```bash
crontab -e
```

添加每日任务（每天凌晨 2 点运行）:
```cron
0 2 * * * cd /path/to/backend && python3 collect_papers_daily.py
```

### 使用 APScheduler（后端内置）

后端已经集成了 APScheduler，但默认禁用。要启用：

1. 编辑 `.env` 文件:
```bash
SCHEDULER_ENABLED=true
SCHEDULER_TIMEZONE=Asia/Shanghai  # 改为你的时区
```

2. 重启后端服务

## 常见问题

### Q: 为什么某些日期没有论文？
A: 系统只保存 arXiv 上有的论文。如果某天没有新论文发表，该日期就不会有数据。

### Q: 点击日历上的日期没反应？
A: 只有点击绿色高亮的日期（有论文的日期）才会跳转。普通日期没有论文数据。

### Q: 如何获取更多历史论文？
A: 运行 `collect_by_date.py`，它会获取更多论文（最多500篇）并按日期组织。

### Q: 论文是按什么日期组织的？
A: 论文按照它们在 arXiv 上的**实际发表日期**（published_date）组织，而不是收集日期。

### Q: WebSocket 连接错误
A: 这是 Next.js 开发服务器的热重载功能，不影响实际使用。可以忽略。

## 系统架构

```
arXiv API (每天更新)
    ↓
后端收集服务 (fetch_papers)
    ↓
数据库 (published_date 作为主要日期)
    ↓
前端 API (按 published_date 查询)
    ↓
用户界面 (日历高亮有论文的日期)
```

## 部署建议

### 生产环境

1. **数据库**: 使用 PostgreSQL
2. **后端**: Railway, Render, 或自建服务器
3. **前端**: Vercel（推荐用于 Next.js）
4. **定时任务**: 使用 cron 或云服务提供的定时任务功能

### 环境变量

确保配置正确的环境变量：
```bash
# 后端 .env
DATABASE_URL=postgresql+asyncpg://user:pass@host/db
API_CORS_ORIGINS=https://yourdomain.com
SCHEDULER_ENABLED=true

# 前端 .env.local
NEXT_PUBLIC_API_URL=https://your-api-domain.com
```

## 维护

### 定期检查

1. 检查收集日志：查看 `collection_logs` 表
2. 监控论文数量：运行查询统计每天收集的论文数
3. 备份数据库：定期备份数据

### 清理旧数据（可选）

如果需要删除旧数据：
```sql
-- 删除特定日期之前的论文
DELETE FROM papers WHERE published_date < '2026-01-01';
```
