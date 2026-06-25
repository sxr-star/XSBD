# 🎓 大学新生报到系统 - API接口文档

---

## 📋 目录

1. [基础配置](#基础配置)
2. [认证模块](#认证模块)
3. [学生模块](#学生模块)
4. [宿舍模块](#宿舍模块)
5. [AI智能模块](#ai智能模块)
6. [公告模块](#公告模块)
7. [管理后台](#管理后台)
8. [错误码说明](#错误码说明)
9. [数据模型](#数据模型)

---

## 🔧 基础配置

### 基础URL
```
http://localhost:8000/api/v1/
```

### 认证方式
- **JWT Token** - 在请求头中携带：
  ```
  Authorization: Bearer <access_token>
  ```

### 响应格式

**成功响应**
```json
{
    "success": true,
    "data": { ... },
    "message": "操作成功"
}
```

**列表响应**
```json
{
    "success": true,
    "count": 100,
    "page": 1,
    "page_size": 10,
    "results": [ ... ]
}
```

**错误响应**
```json
{
    "success": false,
    "code": 400,
    "message": "错误描述"
}
```

---

## 🔐 认证模块

### 1. 学号密码登录

| 参数 | 值 |
|------|------|
| 方法 | POST |
| 路径 | `/auth/login/` |
| 权限 | 公开 |

**请求体**
```json
{
    "username": "2024001",
    "password": "password123"
}
```

**响应**
```json
{
    "success": true,
    "data": {
        "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
        "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
    },
    "message": "登录成功"
}
```

### 2. 手机验证码登录

| 参数 | 值 |
|------|------|
| 方法 | POST |
| 路径 | `/auth/verify_code/` |
| 权限 | 公开 |

**请求体**
```json
{
    "phone": "13800138000",
    "code": "123456"
}
```

### 3. 发送验证码

| 参数 | 值 |
|------|------|
| 方法 | POST |
| 路径 | `/auth/send_code/` |
| 权限 | 公开 |

**请求体**
```json
{
    "phone": "13800138000"
}
```

### 4. Token刷新

| 参数 | 值 |
|------|------|
| 方法 | POST |
| 路径 | `/auth/refresh/` |
| 权限 | 已登录 |

**请求体**
```json
{
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### 5. 检查登录状态

| 参数 | 值 |
|------|------|
| 方法 | GET |
| 路径 | `/auth/check/` |
| 权限 | 公开 |

---

## 👥 学生模块

### 1. 获取个人信息

| 参数 | 值 |
|------|------|
| 方法 | GET |
| 路径 | `/students/profile/` |
| 权限 | 已登录 |

**响应**
```json
{
    "success": true,
    "data": {
        "id": 1,
        "student_id": "2024001",
        "name": "张三",
        "phone": "13800138000",
        "department": "计算机学院",
        "major": "软件工程",
        "class_name": "2024级1班",
        "dorm_info": "1号楼302室",
        "status": "approved"
    }
}
```

### 2. 更新个人信息

| 参数 | 值 |
|------|------|
| 方法 | PUT |
| 路径 | `/students/profile/` |
| 权限 | 已登录 |

**请求体**
```json
{
    "name": "张三",
    "phone": "13800138000",
    "department": "计算机学院",
    "major": "软件工程",
    "class_name": "2024级1班"
}
```

### 3. 提交报到信息

| 参数 | 值 |
|------|------|
| 方法 | POST |
| 路径 | `/students/report/` |
| 权限 | 已登录 |

**请求体**
```json
{
    "real_name": "张三",
    "id_card": "110101199901011234",
    "phone": "13800138000",
    "department": "计算机学院",
    "major": "软件工程",
    "class_name": "2024级1班",
    "dorm_info": "1号楼302室",
    "id_card_front": "base64编码的图片",
    "id_card_back": "base64编码的图片"
}
```

### 4. 查询报到状态

| 参数 | 值 |
|------|------|
| 方法 | GET |
| 路径 | `/students/status/` |
| 权限 | 已登录 |

**响应**
```json
{
    "success": true,
    "data": {
        "status": "approved",
        "report_time": "2024-09-01T10:30:00Z",
        "review_note": ""
    }
}
```

### 5. 用户注册

| 参数 | 值 |
|------|------|
| 方法 | POST |
| 路径 | `/students/register/` |
| 权限 | 公开 |

**请求体**
```json
{
    "username": "2024001",
    "password": "password123",
    "student_id": "2024001",
    "name": "张三"
}
```

---

## 🏠 宿舍模块

### 1. 获取宿舍列表

| 参数 | 值 |
|------|------|
| 方法 | GET |
| 路径 | `/dormitory/list/` |
| 权限 | 已登录 |

**查询参数**
| 参数 | 说明 |
|------|------|
| building | 楼栋号（可选） |
| floor | 楼层（可选） |

**响应**
```json
{
    "success": true,
    "data": [
        {
            "id": 1,
            "building": "1号楼",
            "room_number": "302",
            "floor": 3,
            "type": "四人间",
            "price": 1200,
            "available_beds": 2,
            "total_beds": 4,
            "status": "available"
        }
    ]
}
```

### 2. 获取我的宿舍

| 参数 | 值 |
|------|------|
| 方法 | GET |
| 路径 | `/dormitory/my/` |
| 权限 | 已登录 |

**响应**
```json
{
    "success": true,
    "data": {
        "id": 1,
        "building": "1号楼",
        "room_number": "302",
        "bed_number": 2,
        "mates": [
            {"id": 2, "name": "李四", "student_id": "2024002"}
        ]
    }
}
```

### 3. 选择宿舍

| 参数 | 值 |
|------|------|
| 方法 | POST |
| 路径 | `/dormitory/select/` |
| 权限 | 已登录 |

**请求体**
```json
{
    "room_id": 1,
    "bed_number": 2
}
```

### 4. 获取室友信息

| 参数 | 值 |
|------|------|
| 方法 | GET |
| 路径 | `/dormitory/roommates/{room_id}/` |
| 权限 | 已登录 |

---

## 🤖 AI智能模块

### 1. AI问答

| 参数 | 值 |
|------|------|
| 方法 | POST |
| 路径 | `/ai/chat/` |
| 权限 | 已登录 |

**请求体**
```json
{
    "message": "报到需要准备什么材料？",
    "session_id": "abc123"
}
```

**响应**
```json
{
    "success": true,
    "data": {
        "response": "报到需要准备身份证原件、录取通知书、一寸照片等材料...",
        "session_id": "abc123"
    }
}
```

### 2. 获取FAQ列表

| 参数 | 值 |
|------|------|
| 方法 | GET |
| 路径 | `/ai/faqs/` |
| 权限 | 公开 |

**响应**
```json
{
    "success": true,
    "data": [
        {"id": 1, "question": "报到需要准备什么材料？", "answer": "..."}
    ]
}
```

### 3. 获取对话历史

| 参数 | 值 |
|------|------|
| 方法 | GET |
| 路径 | `/ai/conversations/` |
| 权限 | 已登录 |

---

## 📢 公告模块

### 1. 获取公告列表

| 参数 | 值 |
|------|------|
| 方法 | GET |
| 路径 | `/announcements/` |
| 权限 | 公开 |

**响应**
```json
{
    "success": true,
    "data": [
        {
            "id": 1,
            "title": "关于新生报到的通知",
            "summary": "新生报到时间为9月1日至9月3日...",
            "created_at": "2024-08-01T10:00:00Z"
        }
    ]
}
```

### 2. 获取公告详情

| 参数 | 值 |
|------|------|
| 方法 | GET |
| 路径 | `/announcements/{id}/` |
| 权限 | 公开 |

---

## ⚙️ 管理后台

### 1. 获取学生列表

| 参数 | 值 |
|------|------|
| 方法 | GET |
| 路径 | `/admin/students/` |
| 权限 | 管理员 |

**查询参数**
| 参数 | 说明 |
|------|------|
| page | 页码 |
| page_size | 每页条数 |
| status | 状态筛选 |
| department | 学院筛选 |

**响应**
```json
{
    "success": true,
    "count": 1200,
    "page": 1,
    "page_size": 10,
    "results": [
        {
            "id": 1,
            "student_id": "2024001",
            "name": "张三",
            "department": "计算机学院",
            "status": "pending",
            "report_time": null
        }
    ]
}
```

### 2. 审核操作

| 参数 | 值 |
|------|------|
| 方法 | POST |
| 路径 | `/admin/students/{id}/review/` |
| 权限 | 管理员 |

**请求体**
```json
{
    "action": "approve",
    "reason": ""
}
```

**action 可选值**
- `approve` - 审核通过
- `reject` - 审核驳回

### 3. 获取统计数据

| 参数 | 值 |
|------|------|
| 方法 | GET |
| 路径 | `/admin/statistics/` |
| 权限 | 管理员 |

**响应**
```json
{
    "success": true,
    "data": {
        "total_count": 1200,
        "approved_count": 856,
        "pending_count": 280,
        "rejected_count": 64,
        "report_rate": 71.3
    }
}
```

---

## ❌ 错误码说明

| 状态码 | 说明 |
|--------|------|
| 200 | 请求成功 |
| 201 | 创建成功 |
| 400 | 请求参数错误 |
| 401 | 未登录或Token过期 |
| 403 | 权限不足 |
| 404 | 资源不存在 |
| 500 | 服务器错误 |

---

## 📊 数据模型

### User（用户）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | int | 用户ID |
| username | str | 用户名 |
| password | str | 密码（加密） |
| email | str | 邮箱 |

### StudentProfile（学生档案）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | int | 主键 |
| user | FK | 用户关联 |
| student_id | str | 学号（唯一） |
| name | str | 真实姓名 |
| phone | str | 手机号 |
| department | str | 学院 |
| major | str | 专业 |
| class_name | str | 班级 |
| dorm_info | str | 宿舍信息 |
| status | str | 状态（pending/approved/rejected） |
| report_time | datetime | 报到时间 |

### Dormitory（宿舍）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | int | 主键 |
| building | str | 楼栋号 |
| room_number | str | 房间号 |
| floor | int | 楼层 |
| type | str | 类型（四人间/六人间） |
| price | int | 价格 |
| total_beds | int | 总床位数 |

---

## 📝 接口汇总表

| 模块 | 接口 | 方法 | 路径 |
|------|------|------|------|
| 认证 | 学号登录 | POST | `/auth/login/` |
| 认证 | 验证码登录 | POST | `/auth/verify_code/` |
| 认证 | 发送验证码 | POST | `/auth/send_code/` |
| 认证 | Token刷新 | POST | `/auth/refresh/` |
| 学生 | 获取个人信息 | GET | `/students/profile/` |
| 学生 | 更新个人信息 | PUT | `/students/profile/` |
| 学生 | 提交报到 | POST | `/students/report/` |
| 学生 | 查询状态 | GET | `/students/status/` |
| 学生 | 用户注册 | POST | `/students/register/` |
| 宿舍 | 获取宿舍列表 | GET | `/dormitory/list/` |
| 宿舍 | 获取我的宿舍 | GET | `/dormitory/my/` |
| 宿舍 | 选择宿舍 | POST | `/dormitory/select/` |
| AI | AI问答 | POST | `/ai/chat/` |
| AI | FAQ列表 | GET | `/ai/faqs/` |
| 公告 | 公告列表 | GET | `/announcements/` |
| 公告 | 公告详情 | GET | `/announcements/{id}/` |
| 管理 | 学生列表 | GET | `/admin/students/` |
| 管理 | 审核操作 | POST | `/admin/students/{id}/review/` |
| 管理 | 统计数据 | GET | `/admin/statistics/` |

---

*文档版本: v1.0*  
*更新时间: 2026-06-24*