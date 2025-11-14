from __future__ import annotations

from app.models.schemas import TestCase

TEST_CASES: list[TestCase] = [
  TestCase(
    id=1,
    title='登录页-正常流程',
    description='验证正确的账号与密码能够成功登录系统。'
  ),
  TestCase(
    id=2,
    title='接口限流告警',
    description='模拟 60 秒内超过速率限制时，系统能返回告警信息。'
  ),
  TestCase(
    id=3,
    title='AI 生成测试数据',
    description='调用 AI 生成器创建批量测试数据并校验字段完整性。'
  ),
]
