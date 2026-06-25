# 大学新生报到系统 - 系统设计规格（SPEC）

## 1. 系统概述

基于 Vue3 + Django DRF 的大学新生报到管理系统，采用前后端分离架构。

## 2. 技术架构

### 2.1 前端技术栈
| 技术 | 版本 | 用途 |
|------|------|------|
| Vue | 3.4+ | 前端框架 |
| Vite | 6.5+ | 构建工具 |
| Element Plus | 2.8+ | UI组件库 |
| Pinia | 2.1+ | 状态管理 |
| Vue Router | 4.3+ | 路由管理 |
| Axios | 1.6+ | HTTP客户端 |

### 2.2 后端技术栈
| 技术 | 版本 | 用途 |
|------|------|------|
| Django | 6.0.4 | Web框架 |
| DRF | 3.15+ | REST API |
| JWT | - | 认证授权 |
| PostgreSQL | 18 | 数据库 |

### 2.3 系统架构图
```
┌─────────────────────────────────────────┐
│            前端层 (Vue3)                │
│  学生端 │ 管理端 │ 响应式设计           │
└────────────┬────────────────────────────┘
             │ HTTP/JSON
             ▼
┌─────────────────────────────────────────┐
│         后端层 (Django DRF)             │
│  认证 │ 学生 │ 宿舍 │ AI │ 公告        │
└────────────┬────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────┐
│         数据层 (PostgreSQL)             │
│  Student │ Major │ Dorm │ CheckIn        │
└─────────────────────────────────────────┘
```

## 3. 功能模块规格

### 3.1 用户认证模块
**功能**
- ✅ 学号密码登录
- ✅ 手机验证码登录
- ✅ JWT Token认证
- ✅ Token自动刷新
- ✅ 用户注册

**API接口**
- `POST /api/auth/login/` - 登录
- `POST /api/auth/send_code/` - 发送验证码
- `POST /api/auth/verify_code/` - 验证码登录
- `POST /api/auth/refresh/` - 刷新Token
- `POST /api/auth/logout/` - 退出登录

### 3.2 学生管理模块
**功能**
- ✅ 查看个人信息
- ✅ 修改个人信息
- ✅ 提交报到信息
- ✅ 查看报到状态
- ✅ 身份证照片上传

**API接口**
- `GET /api/students/profile/` - 获取个人信息
- `PUT /api/students/profile/` - 更新个人信息
- `POST /api/students/report/` - 提交报到
- `GET /api/students/status/` - 查询状态

### 3.3 宿舍管理模块
**功能**
- ✅ 查看可选宿舍
- ✅ 选择宿舍床位
- ✅ 查看我的宿舍
- ✅ 查看室友信息

**API接口**
- `GET /api/dormitory/list/` - 宿舍列表
- `GET /api/dormitory/buildings/` - 楼栋列表
- `GET /api/dormitory/my/` - 我的宿舍
- `POST /api/dormitory/select/` - 选择宿舍
- `GET /api/dormitory/roommates/{id}/` - 室友信息

### 3.4 AI智能问答模块
**功能**
- ✅ 智能问答
- ✅ 常见问题FAQ
- ✅ 对话历史
- ✅ 反馈提交

**API接口**
- `POST /api/ai/chat/` - AI问答
- `GET /api/ai/faqs/` - FAQ列表
- `GET /api/ai/conversations/` - 对话历史
- `POST /api/ai/feedback/` - 提交反馈

### 3.5 公告管理模块
**功能**
- ✅ 公告列表
- ✅ 公告详情
- ✅ 按类型筛选

**API接口**
- `GET /api/announcements/` - 公告列表
- `GET /api/announcements/{id}/` - 公告详情

### 3.6 管理后台模块
**功能**
- ✅ 数据统计看板
- ✅ 学生列表管理
- ✅ 审核操作（通过/驳回）
- ✅ 数据导出
- ✅ 学院分布统计

**API接口**
- `GET /api/admin/statistics/` - 统计数据
- `GET /api/admin/students/` - 学生列表
- `GET /api/admin/students/{id}/` - 学生详情
- `POST /api/admin/students/{id}/review/` - 审核操作
- `GET /api/admin/departments/` - 学院列表

## 4. 数据模型规格

### 4.1 StudentProfile
```
- id: Integer (PK)
- student_id: String (学号，唯一)
- real_name: String (姓名)
- gender: String (性别)
- id_card: String (身份证号)
- phone: String (手机号)
- department: String (学院)
- major: String (专业)
- class_name: String (班级)
- dorm_info: String (宿舍信息)
- status: String (pending/approved/rejected)
- report_time: DateTime
- created_at: DateTime
- updated_at: DateTime
```

### 4.2 DormitoryAssignment
```
- id: Integer (PK)
- student: FK(StudentProfile)
- building: String (楼栋)
- room_number: String (房间号)
- bed_number: Integer (床位号)
- assignment_date: DateTime
```

### 4.3 Announcement
```
- id: Integer (PK)
- title: String (标题)
- content: Text (内容)
- priority: String (high/normal/low)
- target_audience: String (all/freshman/graduate)
- published_at: DateTime
```

### 4.4 AIConversation
```
- id: Integer (PK)
- user: FK(User)
- message: Text (用户消息)
- response: Text (AI回复)
- session_id: String
- created_at: DateTime
```

## 5. 响应格式规格

### 5.1 成功响应
```json
{
    "success": true,
    "data": { ... },
    "message": "操作成功"
}
```

### 5.2 列表响应
```json
{
    "success": true,
    "count": 100,
    "page": 1,
    "page_size": 10,
    "results": [ ... ]
}
```

### 5.3 错误响应
```json
{
    "success": false,
    "code": 400,
    "message": "错误描述"
}
```

## 6. 安全规格

### 6.1 认证方式
- JWT Bearer Token
- Token有效期：2小时
- Refresh Token有效期：7天

### 6.2 权限控制
- 学生端：登录后可访问个人信息
- 管理端：需要管理员权限

### 6.3 CORS配置
- 开发环境允许 localhost:5173
- 生产环境需配置正式域名

## 7. 性能规格

- 页面加载时间 < 3秒
- API响应时间 < 500ms
- 支持 1000+ 并发用户
- 图片上传限制：5MB

## 8. 兼容性规格

### 8.1 浏览器支持
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

### 8.2 响应式断点
- 移动端：< 768px
- 平板端：768px - 1024px
- 桌面端：> 1024px

## 9. 项目目录结构

```
freshman-system/
├── frontend/                    # 前端项目
│   ├── src/
│   │   ├── components/         # 公共组件
│   │   ├── views/              # 页面
│   │   ├── stores/              # 状态管理
│   │   ├── router/              # 路由
│   │   ├── utils/               # 工具
│   │   └── App.vue
│   ├── index.html
│   └── package.json
├── backend/                     # 后端项目
│   ├── config/                  # 配置
│   ├── apps/                    # 应用
│   │   ├── auth/               # 认证
│   │   ├── students/           # 学生
│   │   ├── dormitory/          # 宿舍
│   │   ├── ai/                # AI
│   │   └── announcements/     # 公告
│   └── manage.py
├── SPEC.md                      # 本文档
└── PLAN.md                      # 实施计划
```

---

**版本**: v1.0
**最后更新**: 2026-06-23
