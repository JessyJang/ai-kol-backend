# KOL Management System - API Documentation

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication
All API endpoints require authentication using JWT tokens.

### Headers
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

---

## 1. Projects API

### 1.1 Create Project
**Endpoint:** `POST /projects`

**Request Body:**
```json
{
  "name": "Summer Campaign 2024",
  "type": "brand_promotion",
  "platforms": ["xiaohongshu", "douyin"],
  "budget_min": 50000,
  "budget_max": 100000,
  "target_audience": {
    "age": [18, 35],
    "gender": "F",
    "interests": ["beauty", "fashion"]
  },
  "content_requirements": "Focus on product features",
  "start_date": "2024-06-01",
  "deadline": "2024-08-31",
  "success_criteria": {
    "exposure": 5000000,
    "conversion": 1000
  }
}
```

**Response (201):**
```json
{
  "id": 1,
  "name": "Summer Campaign 2024",
  "type": "brand_promotion",
  "status": "draft",
  "created_at": "2024-01-15T10:30:00Z"
}
```

### 1.2 List Projects
**Endpoint:** `GET /projects`

**Query Parameters:**
- `status` (optional): Filter by status (draft, screening, executing, completed, archived)
- `type` (optional): Filter by type
- `skip` (default: 0): Pagination offset
- `limit` (default: 10): Items per page

**Response (200):**
```json
[
  {
    "id": 1,
    "name": "Summer Campaign 2024",
    "type": "brand_promotion",
    "status": "executing",
    "created_at": "2024-01-15T10:30:00Z"
  }
]
```

### 1.3 Get Project Details
**Endpoint:** `GET /projects/{project_id}`

**Response (200):**
```json
{
  "id": 1,
  "name": "Summer Campaign 2024",
  "type": "brand_promotion",
  "platforms": ["xiaohongshu", "douyin"],
  "budget_min": 50000,
  "budget_max": 100000,
  "target_audience": {...},
  "status": "executing",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-20T14:25:00Z"
}
```

### 1.4 Update Project
**Endpoint:** `PUT /projects/{project_id}`

**Request Body:** (same as Create Project)

**Response (200):** Updated project object

### 1.5 Delete Project
**Endpoint:** `DELETE /projects/{project_id}`

**Response (204):** No content

---

## 2. Project KOL List API

### 2.1 Add KOL to Project
**Endpoint:** `POST /projects/{project_id}/kols`

**Request Body:**
```json
{
  "kol_id": 123,
  "status": "screening",
  "priority": "high",
  "notes": "Good fit for beauty products"
}
```

**Response (201):**
```json
{
  "id": 1,
  "project_id": 1,
  "kol_id": 123,
  "status": "screening",
  "priority": "high",
  "notes": "Good fit for beauty products",
  "added_at": "2024-01-15T10:30:00Z"
}
```

### 2.2 Get Project KOL List
**Endpoint:** `GET /projects/{project_id}/kols`

**Query Parameters:**
- `status` (optional): Filter by status
- `priority` (optional): Filter by priority

**Response (200):**
```json
[
  {
    "id": 1,
    "project_id": 1,
    "kol_id": 123,
    "kol_name": "Beauty Influencer",
    "status": "confirmed",
    "priority": "high",
    "added_at": "2024-01-15T10:30:00Z"
  }
]
```

### 2.3 Update KOL Status
**Endpoint:** `PUT /projects/{project_id}/kols/{kol_list_id}`

**Request Body:**
```json
{
  "status": "confirmed",
  "priority": "medium",
  "notes": "Contract signed"
}
```

**Response (200):** Updated KOL list item

### 2.4 Remove KOL from Project
**Endpoint:** `DELETE /projects/{project_id}/kols/{kol_list_id}`

**Response (204):** No content

---

## 3. Tasks API

### 3.1 Create Task
**Endpoint:** `POST /tasks`

**Request Body:**
```json
{
  "project_id": 1,
  "title": "Content Review",
  "description": "Review draft content from KOL",
  "task_type": "content_review",
  "priority": "high",
  "due_date": "2024-02-15",
  "assigned_to": 5
}
```

**Response (201):**
```json
{
  "id": 1,
  "project_id": 1,
  "title": "Content Review",
  "status": "pending",
  "priority": "high",
  "created_at": "2024-01-15T10:30:00Z"
}
```

### 3.2 List Tasks
**Endpoint:** `GET /tasks`

**Query Parameters:**
- `project_id` (optional): Filter by project
- `status` (optional): Filter by status
- `assigned_to` (optional): Filter by assignee
- `skip`, `limit`: Pagination

**Response (200):** Array of task objects

### 3.3 Get Task Details
**Endpoint:** `GET /tasks/{task_id}`

**Response (200):** Full task object

### 3.4 Update Task
**Endpoint:** `PUT /tasks/{task_id}`

**Request Body:**
```json
{
  "status": "in_progress",
  "priority": "medium",
  "notes": "Working on it"
}
```

**Response (200):** Updated task object

### 3.5 Delete Task
**Endpoint:** `DELETE /tasks/{task_id}`

**Response (204):** No content

---

## 4. Content API

### 4.1 Create Content
**Endpoint:** `POST /contents`

**Request Body:**
```json
{
  "project_id": 1,
  "kol_id": 123,
  "platform": "xiaohongshu",
  "content_type": "post",
  "title": "Summer Beauty Tips",
  "description": "10 beauty tips for summer",
  "scheduled_date": "2024-06-15",
  "url": "https://xiaohongshu.com/post/123"
}
```

**Response (201):**
```json
{
  "id": 1,
  "project_id": 1,
  "kol_id": 123,
  "status": "draft",
  "created_at": "2024-01-15T10:30:00Z"
}
```

### 4.2 List Contents
**Endpoint:** `GET /contents`

**Query Parameters:**
- `project_id` (optional)
- `kol_id` (optional)
- `platform` (optional)
- `status` (optional)

**Response (200):** Array of content objects

### 4.3 Get Content Details
**Endpoint:** `GET /contents/{content_id}`

**Response (200):** Full content object

### 4.4 Update Content
**Endpoint:** `PUT /contents/{content_id}`

**Request Body:**
```json
{
  "status": "published",
  "published_date": "2024-06-15",
  "performance": {
    "views": 50000,
    "likes": 2500,
    "comments": 150,
    "shares": 80
  }
}
```

**Response (200):** Updated content object

### 4.5 Delete Content
**Endpoint:** `DELETE /contents/{content_id}`

**Response (204):** No content

---

## 5. Collaborations API

### 5.1 Create Collaboration
**Endpoint:** `POST /collaborations`

**Request Body:**
```json
{
  "project_id": 1,
  "kol_id": 123,
  "platform": "xiaohongshu",
  "content_type": "post",
  "price": 10000,
  "start_date": "2024-06-01",
  "end_date": "2024-06-30",
  "deliverables": ["1 post", "3 stories"],
  "expected_metrics": {
    "min_views": 100000,
    "min_engagement": 5000
  }
}
```

**Response (201):**
```json
{
  "id": 1,
  "project_id": 1,
  "kol_id": 123,
  "status": "pending",
  "created_at": "2024-01-15T10:30:00Z"
}
```

### 5.2 List Collaborations
**Endpoint:** `GET /collaborations`

**Query Parameters:**
- `project_id` (optional)
- `kol_id` (optional)
- `status` (optional)
- `platform` (optional)

**Response (200):** Array of collaboration objects

### 5.3 Get Collaboration Details
**Endpoint:** `GET /collaborations/{collaboration_id}`

**Response (200):** Full collaboration object

### 5.4 Update Collaboration
**Endpoint:** `PUT /collaborations/{collaboration_id}`

**Request Body:**
```json
{
  "status": "completed",
  "actual_metrics": {
    "views": 150000,
    "likes": 7500,
    "comments": 450,
    "shares": 200
  },
  "roi": 15.5
}
```

**Response (200):** Updated collaboration object

### 5.5 Delete Collaboration
**Endpoint:** `DELETE /collaborations/{collaboration_id}`

**Response (204):** No content

---

## 6. Analytics API

### 6.1 Get Dashboard Overview
**Endpoint:** `GET /analytics/dashboard`

**Query Parameters:**
- `start_date` (optional): Filter start date (YYYY-MM-DD)
- `end_date` (optional): Filter end date (YYYY-MM-DD)

**Response (200):**
```json
{
  "total_projects": 15,
  "active_projects": 8,
  "total_investment": 1500000,
  "total_revenue": 2250000,
  "overall_roi": 50.0,
  "total_kols": 45,
  "total_collaborations": 120,
  "platform_distribution": {
    "xiaohongshu": 60,
    "douyin": 40,
    "weibo": 20
  },
  "top_performing_kols": [
    {
      "kol_id": 123,
      "kol_name": "Beauty Expert",
      "total_collaborations": 8,
      "average_roi": 65.5
    }
  ]
}
```

### 6.2 Get KOL Analytics
**Endpoint:** `GET /analytics/kol/{kol_id}`

**Query Parameters:**
- `project_id` (optional): Filter by project
- `platform` (optional): Filter by platform
- `start_date`, `end_date` (optional): Date range

**Response (200):**
```json
{
  "kol_id": 123,
  "kol_name": "Beauty Expert",
  "performance": {
    "total_collaborations": 8,
    "total_investment": 80000,
    "total_revenue": 132000,
    "average_roi": 65.0,
    "total_engagement": 250000,
    "average_engagement_rate": 5.5,
    "platforms": {
      "xiaohongshu": {
        "collaborations": 5,
        "investment": 50000,
        "avg_roi": 70.0
      },
      "douyin": {
        "collaborations": 3,
        "investment": 30000,
        "avg_roi": 55.0
      }
    }
  },
  "recent_collaborations": [...]
}
```

### 6.3 Get Project Analytics
**Endpoint:** `GET /analytics/project/{project_id}`

**Response (200):**
```json
{
  "project_id": 1,
  "project_name": "Summer Campaign 2024",
  "performance": {
    "total_collaborations": 12,
    "total_spent": 120000,
    "total_budget": 150000,
    "budget_utilization": 80.0,
    "total_revenue": 180000,
    "overall_roi": 50.0,
    "average_engagement_rate": 5.8,
    "completion_rate": 75.0
  },
  "platform_breakdown": [
    {
      "platform": "xiaohongshu",
      "collaborations": 7,
      "investment": 70000,
      "revenue": 105000,
      "roi": 50.0,
      "avg_engagement_rate": 6.2
    },
    {
      "platform": "douyin",
      "collaborations": 5,
      "investment": 50000,
      "revenue": 75000,
      "roi": 50.0,
      "avg_engagement_rate": 5.2
    }
  ],
  "top_kols": [
    {
      "kol_id": 123,
      "kol_name": "Beauty Expert",
      "collaborations": 3,
      "roi": 65.0
    }
  ],
  "timeline": [...]
}
```

### 6.4 Get Platform Comparison
**Endpoint:** `GET /analytics/platforms/comparison`

**Query Parameters:**
- `project_id` (optional)
- `start_date`, `end_date` (optional)

**Response (200):**
```json
{
  "platforms": [
    {
      "platform": "xiaohongshu",
      "total_collaborations": 60,
      "total_investment": 600000,
      "total_revenue": 900000,
      "average_roi": 50.0,
      "average_engagement_rate": 6.5,
      "top_kols": [...]
    },
    {
      "platform": "douyin",
      "total_collaborations": 40,
      "total_investment": 400000,
      "total_revenue": 580000,
      "average_roi": 45.0,
      "average_engagement_rate": 5.2,
      "top_kols": [...]
    }
  ],
  "best_roi_platform": "xiaohongshu",
  "best_engagement_platform": "xiaohongshu",
  "most_used_platform": "xiaohongshu"
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid input data"
}
```

### 401 Unauthorized
```json
{
  "detail": "Not authenticated"
}
```

### 403 Forbidden
```json
{
  "detail": "Not enough permissions"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "name"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## Data Types

### Project Status
- `draft`: Initial state
- `screening`: Selecting KOLs
- `executing`: Campaign in progress
- `completed`: Campaign finished
- `archived`: Archived project

### Project Type
- `new_product`: New product launch
- `brand_promotion`: Brand awareness
- `sales_campaign`: Sales focused
- `daily_seeding`: Regular content

### Task Type
- `kol_screening`: KOL selection
- `contract_negotiation`: Contract work
- `content_review`: Content approval
- `data_analysis`: Analytics review
- `follow_up`: Follow-up tasks

### Task Status
- `pending`: Not started
- `in_progress`: In progress
- `completed`: Finished
- `cancelled`: Cancelled

### Content Type
- `post`: Regular post
- `video`: Video content
- `live`: Live streaming
- `story`: Short story

### Content Status
- `draft`: Being created
- `review`: Under review
- `scheduled`: Scheduled
- `published`: Published
- `archived`: Archived

### Collaboration Status
- `pending`: Awaiting confirmation
- `confirmed`: Confirmed
- `in_progress`: Ongoing
- `completed`: Finished
- `cancelled`: Cancelled

### Priority Levels
- `low`: Low priority
- `medium`: Medium priority
- `high`: High priority
- `urgent`: Urgent

### Platforms
- `xiaohongshu`: Little Red Book
- `douyin`: Douyin/TikTok
- `weibo`: Weibo
- `bilibili`: Bilibili
- `kuaishou`: Kuaishou

---

## Rate Limiting

- Default: 100 requests per minute per user
- Burst: 200 requests per minute

## Pagination

All list endpoints support pagination:
- `skip`: Number of items to skip (default: 0)
- `limit`: Maximum items to return (default: 10, max: 100)

**Response Headers:**
```
X-Total-Count: 150
X-Page-Size: 10
X-Page-Number: 1
```

## Versioning

API version is included in the URL: `/api/v1/`

Current version: v1
