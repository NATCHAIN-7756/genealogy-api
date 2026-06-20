# 家谱管理系统 API

多用户多家族家谱管理平台后端API

## 功能模块

- 用户系统: 微信登录、会员管理
- 家族管理: 创建/加入家族、角色权限
- 成员录入: 父母/子女/配偶关系
- 家族树可视化: 无限代树图浏览
- 智能匹配: 基于姓名/籍贯/生日的匹配算法
- 图书阅读器: 上传家谱图书、OCR识别、标注
- 历史版本: 家谱快照管理
- 微信支付: 解锁匹配、会员订阅

## 技术栈

- FastAPI + Python 3.11
- MySQL 8.0 + SQLAlchemy
- Redis 7.0
- Docker Compose

## 快速开始

pip install -e .
python -m uvicorn app.main:app --reload

## API文档

启动后访问: http://localhost:8000/docs
