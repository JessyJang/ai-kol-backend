#!/usr/bin/env python3
"""
Demo Data Generator for KOL Management System
Creates realistic sample data for testing and demonstration
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime, timedelta, timezone
import random

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import AsyncSessionLocal
from app.models.user import User
from app.models.project import Project, ProjectStatus, ProjectType
from app.models.kol import KOL
from app.models.task import Task, TaskStatus, TaskPriority, TaskType
from app.models.content import Content, ContentType, ContentStatus
from sqlalchemy import select

# Sample data
PROJECTS = [
    {
        "name": "春季新品推广",
        "type": ProjectType.NEW_PRODUCT,
        "platforms": ["xiaohongshu", "douyin"],
        "budget_min": 400000,
        "budget_max": 600000,
        "content_requirements": "推广2026年春季新款服装系列，目标年轻女性群体",
        "status": ProjectStatus.EXECUTING,
        "start_date": (datetime.now() - timedelta(days=30)).date(),
        "deadline": (datetime.now() + timedelta(days=60)).date()
    },
    {
        "name": "618大促预热",
        "type": ProjectType.SALES_CAMPAIGN,
        "platforms": ["douyin", "kuaishou", "xiaohongshu"],
        "budget_min": 700000,
        "budget_max": 900000,
        "content_requirements": "618购物节预热活动，联合多平台KOL进行推广",
        "status": ProjectStatus.SCREENING,
        "start_date": (datetime.now() + timedelta(days=15)).date(),
        "deadline": (datetime.now() + timedelta(days=75)).date()
    },
    {
        "name": "美妆品牌合作",
        "type": ProjectType.BRAND_PROMOTION,
        "platforms": ["xiaohongshu", "douyin"],
        "budget_min": 250000,
        "budget_max": 350000,
        "content_requirements": "与知名美妆品牌联合推广，重点在小红书和抖音",
        "status": ProjectStatus.EXECUTING,
        "start_date": (datetime.now() - timedelta(days=15)).date(),
        "deadline": (datetime.now() + timedelta(days=45)).date()
    },
    {
        "name": "电子产品测评",
        "type": ProjectType.NEW_PRODUCT,
        "platforms": ["bilibili", "douyin"],
        "budget_min": 500000,
        "budget_max": 700000,
        "content_requirements": "新款智能手机测评推广，目标数码爱好者",
        "status": ProjectStatus.EXECUTING,
        "start_date": (datetime.now() - timedelta(days=20)).date(),
        "deadline": (datetime.now() + timedelta(days=40)).date()
    },
    {
        "name": "健康食品推广",
        "type": ProjectType.DAILY_SEEDING,
        "platforms": ["xiaohongshu", "weibo"],
        "budget_min": 180000,
        "budget_max": 220000,
        "content_requirements": "有机健康食品系列推广，目标健康生活爱好者",
        "status": ProjectStatus.COMPLETED,
        "start_date": (datetime.now() - timedelta(days=90)).date(),
        "deadline": (datetime.now() - timedelta(days=10)).date()
    }
]

KOLS = [
    {"name": "小红薯Amy", "primary_platform": "xiaohongshu", "tags": ["时尚", "美妆", "穿搭"], "content_style": "review", "overall_rating": 4.5},
    {"name": "抖音时尚君", "primary_platform": "douyin", "tags": ["时尚", "穿搭", "生活"], "content_style": "daily", "overall_rating": 4.8},
    {"name": "微博美妆达人", "primary_platform": "weibo", "tags": ["美妆", "护肤", "测评"], "content_style": "review", "overall_rating": 4.3},
    {"name": "B站科技喵", "primary_platform": "bilibili", "tags": ["数码", "科技", "测评"], "content_style": "review", "overall_rating": 4.7},
    {"name": "快手生活家", "primary_platform": "kuaishou", "tags": ["生活", "日常", "分享"], "content_style": "daily", "overall_rating": 4.2},
    {"name": "小红书穿搭", "primary_platform": "xiaohongshu", "tags": ["穿搭", "时尚", "搭配"], "content_style": "tutorial", "overall_rating": 4.6},
    {"name": "抖音美食家", "primary_platform": "douyin", "tags": ["美食", "探店", "生活"], "content_style": "story", "overall_rating": 4.4},
    {"name": "B站数码君", "primary_platform": "bilibili", "tags": ["数码", "评测", "科技"], "content_style": "review", "overall_rating": 4.9},
    {"name": "微信公众号", "primary_platform": "wechat", "tags": ["生活", "资讯", "分享"], "content_style": "story", "overall_rating": 4.1},
    {"name": "小红书健康", "primary_platform": "xiaohongshu", "tags": ["健康", "生活", "养生"], "content_style": "tutorial", "overall_rating": 4.5}
]

TASKS = [
    {"title": "春季新品拍摄素材准备", "task_type": TaskType.CONTENT_REVIEW, "priority": TaskPriority.HIGH, "status": TaskStatus.IN_PROGRESS},
    {"title": "联系小红薯Amy商务合作", "task_type": TaskType.NEGOTIATION, "priority": TaskPriority.URGENT, "status": TaskStatus.IN_PROGRESS},
    {"title": "618活动方案策划", "task_type": TaskType.KOL_SCREENING, "priority": TaskPriority.HIGH, "status": TaskStatus.PENDING},
    {"title": "美妆品牌合作协议签署", "task_type": TaskType.CONTRACT_SIGNING, "priority": TaskPriority.URGENT, "status": TaskStatus.COMPLETED},
    {"title": "电子产品测评视频脚本", "task_type": TaskType.CONTENT_REVIEW, "priority": TaskPriority.MEDIUM, "status": TaskStatus.IN_PROGRESS},
    {"title": "健康食品推广效果分析", "task_type": TaskType.DATA_COLLECTION, "priority": TaskPriority.LOW, "status": TaskStatus.COMPLETED},
    {"title": "抖音直播活动筹备", "task_type": TaskType.PUBLISH_TRACKING, "priority": TaskPriority.HIGH, "status": TaskStatus.PENDING},
    {"title": "B站UP主联系名单整理", "task_type": TaskType.KOL_SCREENING, "priority": TaskPriority.MEDIUM, "status": TaskStatus.IN_PROGRESS},
    {"title": "微博话题运营策略", "task_type": TaskType.CONTENT_REVIEW, "priority": TaskPriority.MEDIUM, "status": TaskStatus.PENDING},
    {"title": "小红书笔记数据追踪", "task_type": TaskType.DATA_COLLECTION, "priority": TaskPriority.LOW, "status": TaskStatus.IN_PROGRESS},
    {"title": "快手短视频内容审核", "task_type": TaskType.CONTENT_REVIEW, "priority": TaskPriority.MEDIUM, "status": TaskStatus.PENDING},
    {"title": "微信公众号推文排期", "task_type": TaskType.PUBLISH_TRACKING, "priority": TaskPriority.LOW, "status": TaskStatus.COMPLETED},
    {"title": "KOL合作费用结算", "task_type": TaskType.CONTRACT_SIGNING, "priority": TaskPriority.URGENT, "status": TaskStatus.PENDING},
    {"title": "月度营销报告撰写", "task_type": TaskType.DATA_COLLECTION, "priority": TaskPriority.HIGH, "status": TaskStatus.IN_PROGRESS},
    {"title": "下月预算规划", "task_type": TaskType.KOL_SCREENING, "priority": TaskPriority.MEDIUM, "status": TaskStatus.PENDING}
]

CONTENTS = [
    {"title": "春季穿搭指南", "platform": "xiaohongshu", "content_type": ContentType.IMAGE_TEXT, "status": ContentStatus.PUBLISHED, "metrics": {"views": 45000, "likes": 3200, "comments": 580, "shares": 420}},
    {"title": "新品开箱测评", "platform": "douyin", "content_type": ContentType.VIDEO, "status": ContentStatus.PUBLISHED, "metrics": {"views": 180000, "likes": 12500, "comments": 890, "shares": 1200}},
    {"title": "美妆教程分享", "platform": "bilibili", "content_type": ContentType.VIDEO, "status": ContentStatus.PUBLISHED, "metrics": {"views": 95000, "likes": 8900, "comments": 1200, "shares": 650}},
    {"title": "618预热活动", "platform": "weibo", "content_type": ContentType.IMAGE_TEXT, "status": ContentStatus.PENDING_REVIEW, "metrics": {"views": 0, "likes": 0, "comments": 0, "shares": 0}},
    {"title": "直播带货预告", "platform": "douyin", "content_type": ContentType.LIVESTREAM, "status": ContentStatus.PUBLISHED, "metrics": {"views": 250000, "likes": 18000, "comments": 2500, "shares": 890}},
    {"title": "健康生活小贴士", "platform": "xiaohongshu", "content_type": ContentType.IMAGE_TEXT, "status": ContentStatus.PUBLISHED, "metrics": {"views": 32000, "likes": 2100, "comments": 340, "shares": 280}},
    {"title": "数码产品对比", "platform": "bilibili", "content_type": ContentType.VIDEO, "status": ContentStatus.PUBLISHED, "metrics": {"views": 120000, "likes": 9800, "comments": 1800, "shares": 920}},
    {"title": "品牌故事系列", "platform": "wechat", "content_type": ContentType.IMAGE_TEXT, "status": ContentStatus.PUBLISHED, "metrics": {"views": 28000, "likes": 1500, "comments": 120, "shares": 450}},
    {"title": "快手短视频挑战", "platform": "kuaishou", "content_type": ContentType.SHORT_VIDEO, "status": ContentStatus.PUBLISHED, "metrics": {"views": 85000, "likes": 6200, "comments": 580, "shares": 720}},
    {"title": "时尚潮流解析", "platform": "xiaohongshu", "content_type": ContentType.IMAGE_TEXT, "status": ContentStatus.PUBLISHED, "metrics": {"views": 52000, "likes": 4100, "comments": 680, "shares": 590}},
    {"title": "探店美食推荐", "platform": "douyin", "content_type": ContentType.VIDEO, "status": ContentStatus.PUBLISHED, "metrics": {"views": 150000, "likes": 11000, "comments": 980, "shares": 850}},
    {"title": "护肤心得分享", "platform": "xiaohongshu", "content_type": ContentType.IMAGE_TEXT, "status": ContentStatus.PUBLISHED, "metrics": {"views": 38000, "likes": 2800, "comments": 420, "shares": 350}},
    {"title": "科技产品测评", "platform": "bilibili", "content_type": ContentType.VIDEO, "status": ContentStatus.DRAFT, "metrics": {"views": 0, "likes": 0, "comments": 0, "shares": 0}},
    {"title": "生活日常Vlog", "platform": "douyin", "content_type": ContentType.VIDEO, "status": ContentStatus.PUBLISHED, "metrics": {"views": 92000, "likes": 7100, "comments": 650, "shares": 480}},
    {"title": "微博话题互动", "platform": "weibo", "content_type": ContentType.IMAGE_TEXT, "status": ContentStatus.PUBLISHED, "metrics": {"views": 68000, "likes": 4500, "comments": 890, "shares": 1200}}
]


async def create_demo_data():
    """
    Create demo data for the KOL Management System
    """
    async with AsyncSessionLocal() as session:
        try:
            # Get the first user (assumed to be the logged-in user)
            result = await session.execute(select(User).limit(1))
            user = result.scalar_one_or_none()
            
            if not user:
                print("Error: No user found. Please create a user first.")
                return
            
            print(f"Creating demo data for user: {user.username}\n")
            
            # Create projects
            print("Creating projects...")
            projects = []
            for proj_data in PROJECTS:
                project = Project(
                    **proj_data,
                    created_by=user.id
                )
                session.add(project)
                projects.append(project)
            await session.flush()
            print(f"✓ Created {len(projects)} projects\n")
            
            # Create KOLs
            print("Creating KOLs...")
            kols = []
            for kol_data in KOLS:
                kol = KOL(
                    **kol_data,
                    bio=f"{kol_data['name']}的个人简介",
                    commercial_degree=random.randint(3, 8),
                    collaboration_count=random.randint(5, 50),
                    avg_roi=round(random.uniform(1.5, 5.0), 2)
                )
                session.add(kol)
                kols.append(kol)
            await session.flush()
            print(f"✓ Created {len(kols)} KOLs\n")
            
            # Create tasks
            print("Creating tasks...")
            tasks = []
            for i, task_data in enumerate(TASKS):
                # Assign to random project
                project = random.choice(projects)
                
                # Set dates based on status
                now = datetime.now(timezone.utc)
                if task_data['status'] == TaskStatus.COMPLETED:
                    due_date = now - timedelta(days=random.randint(1, 10))
                    completed_at = due_date + timedelta(hours=random.randint(1, 48))
                else:
                    due_date = now + timedelta(days=random.randint(5, 30))
                    completed_at = None
                
                task = Task(
                    title=task_data['title'],
                    description=f"任务描述：{task_data['title']}",
                    task_type=task_data['task_type'],
                    priority=task_data['priority'],
                    status=task_data['status'],
                    due_date=due_date,
                    completed_at=completed_at,
                    progress=100 if task_data['status'] == TaskStatus.COMPLETED else random.randint(0, 80),
                    project_id=project.id,
                    assignee_id=user.id,
                    creator_id=user.id
                )
                session.add(task)
                tasks.append(task)
            await session.flush()
            print(f"✓ Created {len(tasks)} tasks\n")
            
            # Note: Contents require ProjectKOLList entries, which is complex
            # For now, we'll skip content creation
            print("Note: Content creation skipped (requires ProjectKOLList setup)\n")
            
            # Commit all changes
            await session.commit()
            
            print("="*60)
            print("✓ Demo data created successfully!")
            print("="*60)
            print(f"\nSummary:")
            print(f"  • Projects: {len(projects)}")
            print(f"  • KOLs: {len(kols)}")
            print(f"  • Tasks: {len(tasks)}")
            print(f"\nYou can now explore the platform with realistic data!\n")
            
        except Exception as e:
            await session.rollback()
            print(f"Error creating demo data: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    print("\n" + "="*60)
    print("KOL Management System - Demo Data Generator")
    print("="*60 + "\n")
    asyncio.run(create_demo_data())
