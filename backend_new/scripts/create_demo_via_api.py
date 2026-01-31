#!/usr/bin/env python3
"""
Demo Data Generator via API
Creates realistic sample data by calling API endpoints
"""

import asyncio
import httpx
import json
from datetime import datetime, timedelta, timezone
import random

BASE_URL = "http://localhost:8001/api/v1"

# Login credentials (adjust based on your test user)
LOGIN_DATA = {
    "username": "testuser123",
    "password": "Test123456"
}

# Sample data
PROJECTS = [
    {
        "name": "春季新品推广",
        "type": "new_product",
        "platforms": ["xiaohongshu", "douyin"],
        "budget_min": 400000,
        "budget_max": 600000,
        "content_requirements": "推广2026年春季新款服装系列，目标年轻女性群体",
        "status": "executing",
        "start_date": (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"),
        "deadline": (datetime.now() + timedelta(days=60)).strftime("%Y-%m-%d")
    },
    {
        "name": "618大促预热",
        "type": "sales_campaign",
        "platforms": ["douyin", "kuaishou", "xiaohongshu"],
        "budget_min": 700000,
        "budget_max": 900000,
        "content_requirements": "618购物节预热活动，联合多平台KOL进行推广",
        "status": "screening",
        "start_date": (datetime.now() + timedelta(days=15)).strftime("%Y-%m-%d"),
        "deadline": (datetime.now() + timedelta(days=75)).strftime("%Y-%m-%d")
    },
    {
        "name": "美妆品牌合作",
        "type": "brand_promotion",
        "platforms": ["xiaohongshu", "douyin"],
        "budget_min": 250000,
        "budget_max": 350000,
        "content_requirements": "与知名美妆品牌联合推广，重点在小红书和抖音",
        "status": "executing",
        "start_date": (datetime.now() - timedelta(days=15)).strftime("%Y-%m-%d"),
        "deadline": (datetime.now() + timedelta(days=45)).strftime("%Y-%m-%d")
    },
    {
        "name": "电子产品测评",
        "type": "new_product",
        "platforms": ["bilibili", "douyin"],
        "budget_min": 500000,
        "budget_max": 700000,
        "content_requirements": "新款智能手机测评推广，目标数码爱好者",
        "status": "executing",
        "start_date": (datetime.now() - timedelta(days=20)).strftime("%Y-%m-%d"),
        "deadline": (datetime.now() + timedelta(days=40)).strftime("%Y-%m-%d")
    },
    {
        "name": "健康食品推广",
        "type": "daily_seeding",
        "platforms": ["xiaohongshu", "weibo"],
        "budget_min": 180000,
        "budget_max": 220000,
        "content_requirements": "有机健康食品系列推广，目标健康生活爱好者",
        "status": "completed",
        "start_date": (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d"),
        "deadline": (datetime.now() - timedelta(days=10)).strftime("%Y-%m-%d")
    }
]

KOLS = [
    {"name": "小红薯Amy", "primary_platform": "xiaohongshu", "tags": ["时尚", "美妆", "穿搭"], "bio": "小红书时尚美妆博主，专注分享穿搭技巧"},
    {"name": "抖音时尚君", "primary_platform": "douyin", "tags": ["时尚", "穿搭", "生活"], "bio": "抖音时尚达人，日常穿搭分享"},
    {"name": "微博美妆达人", "primary_platform": "weibo", "tags": ["美妆", "护肤", "测评"], "bio": "微博美妆博主，专业产品测评"},
    {"name": "B站科技喵", "primary_platform": "bilibili", "tags": ["数码", "科技", "测评"], "bio": "B站数码UP主，科技产品深度评测"},
    {"name": "快手生活家", "primary_platform": "kuaishou", "tags": ["生活", "日常", "分享"], "bio": "快手生活博主，记录美好日常"},
    {"name": "小红书穿搭", "primary_platform": "xiaohongshu", "tags": ["穿搭", "时尚", "搭配"], "bio": "小红书穿搭博主，教你穿出时尚感"},
    {"name": "抖音美食家", "primary_platform": "douyin", "tags": ["美食", "探店", "生活"], "bio": "抖音美食探店达人"},
    {"name": "B站数码君", "primary_platform": "bilibili", "tags": ["数码", "评测", "科技"], "bio": "B站数码评测UP主"},
    {"name": "微信公众号", "primary_platform": "wechat", "tags": ["生活", "资讯", "分享"], "bio": "微信公众号运营者"},
    {"name": "小红书健康", "primary_platform": "xiaohongshu", "tags": ["健康", "生活", "养生"], "bio": "小红书健康生活博主"}
]

TASKS = [
    {"title": "春季新品拍摄素材准备", "task_type": "content_review", "priority": "high", "status": "in_progress", "description": "准备春季新品的拍摄素材和脚本"},
    {"title": "联系小红薯Amy商务合作", "task_type": "negotiation", "priority": "urgent", "status": "in_progress", "description": "与小红薯Amy洽谈商务合作事宜"},
    {"title": "618活动方案策划", "task_type": "kol_screening", "priority": "high", "status": "pending", "description": "制定618大促的营销活动方案"},
    {"title": "美妆品牌合作协议签署", "task_type": "contract_signing", "priority": "urgent", "status": "completed", "description": "完成美妆品牌合作协议的签署"},
    {"title": "电子产品测评视频脚本", "task_type": "content_review", "priority": "medium", "status": "in_progress", "description": "撰写电子产品测评视频脚本"},
    {"title": "健康食品推广效果分析", "task_type": "data_collection", "priority": "low", "status": "completed", "description": "分析健康食品推广活动的效果数据"},
    {"title": "抖音直播活动筹备", "task_type": "publish_tracking", "priority": "high", "status": "pending", "description": "筹备抖音直播带货活动"},
    {"title": "B站UP主联系名单整理", "task_type": "kol_screening", "priority": "medium", "status": "in_progress", "description": "整理和筛选B站UP主联系名单"},
    {"title": "微博话题运营策略", "task_type": "content_review", "priority": "medium", "status": "pending", "description": "制定微博话题运营策略"},
    {"title": "小红书笔记数据追踪", "task_type": "data_collection", "priority": "low", "status": "in_progress", "description": "追踪小红书笔记的数据表现"},
]


async def create_demo_data():
    """
    Create demo data via API calls
    """
    async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
        try:
            # Login
            print("Logging in...")
            login_response = await client.post(
                f"{BASE_URL}/auth/login",
                data=LOGIN_DATA,
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            
            if login_response.status_code != 200:
                print(f"Login failed: {login_response.text}")
                return
            
            auth_data = login_response.json()
            token = auth_data["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            
            print(f"✓ Logged in successfully\n")
            
            # Create projects
            print("Creating projects...")
            project_ids = []
            for proj_data in PROJECTS:
                try:
                    response = await client.post(
                        f"{BASE_URL}/projects/",
                        json=proj_data,
                        headers=headers
                    )
                    if response.status_code in [200, 201]:
                        project = response.json()
                        project_ids.append(project["id"])
                        print(f"  ✓ Created: {proj_data['name']}")
                    else:
                        print(f"  ✗ Failed to create {proj_data['name']}: {response.text}")
                except Exception as e:
                    print(f"  ✗ Error creating {proj_data['name']}: {e}")
            
            print(f"\n✓ Created {len(project_ids)} projects\n")
            
            # Create KOLs
            print("Creating KOLs...")
            kol_ids = []
            for kol_data in KOLS:
                try:
                    response = await client.post(
                        f"{BASE_URL}/kols/",
                        json=kol_data,
                        headers=headers
                    )
                    if response.status_code in [200, 201]:
                        kol = response.json()
                        kol_ids.append(kol["id"])
                        print(f"  ✓ Created: {kol_data['name']}")
                    else:
                        print(f"  ✗ Failed to create {kol_data['name']}: {response.text}")
                except Exception as e:
                    print(f"  ✗ Error creating {kol_data['name']}: {e}")
            
            print(f"\n✓ Created {len(kol_ids)} KOLs\n")
            
            # Create tasks
            task_count = 0
            if project_ids:
                print("Creating tasks...")
                for task_data in TASKS:
                    try:
                        # Assign to random project
                        project_id = random.choice(project_ids)
                        
                        # Set due date in ISO format with UTC timezone
                        if task_data['status'] == 'completed':
                            due_date = (datetime.now(timezone.utc) - timedelta(days=random.randint(1, 10))).isoformat()
                        else:
                            due_date = (datetime.now(timezone.utc) + timedelta(days=random.randint(5, 30))).isoformat()
                        
                        # Remove status from payload (will be set by backend)
                        task_payload = {
                            "title": task_data["title"],
                            "description": task_data["description"],
                            "task_type": task_data["task_type"],
                            "priority": task_data["priority"],
                            "project_id": project_id,
                            "due_date": due_date
                        }
                        
                        response = await client.post(
                            f"{BASE_URL}/tasks/",
                            json=task_payload,
                            headers=headers
                        )
                        if response.status_code in [200, 201]:
                            task_count += 1
                            print(f"  ✓ Created: {task_data['title']}")
                        else:
                            print(f"  ✗ Failed to create {task_data['title']}")
                            print(f"     Status: {response.status_code}")
                            print(f"     Response: {response.text}")
                            print(f"     Payload: {task_payload}")
                    except Exception as e:
                        print(f"  ✗ Error creating {task_data['title']}: {e}")
                
                print(f"\n✓ Created {task_count} tasks\n")
            
            print("="*60)
            print("✓ Demo data created successfully via API!")
            print("="*60)
            print(f"\nSummary:")
            print(f"  • Projects: {len(project_ids)}")
            print(f"  • KOLs: {len(kol_ids)}")
            print(f"  • Tasks: {task_count}")
            print(f"\nYou can now explore the platform with realistic data!\n")
            
        except Exception as e:
            print(f"Error creating demo data: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    print("\n" + "="*60)
    print("KOL Management System - Demo Data Generator (API)")
    print("="*60 + "\n")
    asyncio.run(create_demo_data())
