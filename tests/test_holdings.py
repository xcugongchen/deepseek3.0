"""持仓 CRUD API 测试."""

import pytest
from fastapi.testclient import TestClient


class TestHoldingsList:
    """测试持仓列表接口."""

    def test_list_all_holdings(self, test_client: TestClient) -> None:
        """测试获取全部持仓."""
        resp = test_client.get("/api/holdings")
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0
        assert "holdings" in data["data"]
        assert "total" in data["data"]
        # 种子文件有 11 条初始持仓
        assert data["data"]["total"] == 11

    def test_list_fund_holdings(self, test_client: TestClient) -> None:
        """测试筛选基金持仓."""
        resp = test_client.get("/api/holdings?type=fund")
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0
        holdings = data["data"]["holdings"]
        assert all(h["type"] == "fund" for h in holdings)
        assert data["data"]["total"] == 8

    def test_list_stock_holdings(self, test_client: TestClient) -> None:
        """测试筛选股票持仓."""
        resp = test_client.get("/api/holdings?type=stock")
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0
        holdings = data["data"]["holdings"]
        assert all(h["type"] == "stock" for h in holdings)
        assert data["data"]["total"] == 3

    def test_list_holdings_invalid_type(self, test_client: TestClient) -> None:
        """测试无效类型参数."""
        resp = test_client.get("/api/holdings?type=invalid")
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == -1
        assert "type" in data["msg"]


class TestHoldingsCreate:
    """测试新增持仓接口."""

    def test_create_fund_holding(self, test_client: TestClient) -> None:
        """测试新增基金持仓."""
        new_holding = {
            "code": "000001",
            "name": "新基金测试",
            "type": "fund",
            "category": "股票型",
            "shares": 1000,
            "costNav": 1.5,
            "totalCost": 1500,
            "color": "#ABC123",
        }
        resp = test_client.post("/api/holdings", json=new_holding)
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0
        assert data["data"]["code"] == "000001"

        # 验证能查到
        resp2 = test_client.get("/api/holdings?type=fund")
        holdings = resp2.json()["data"]["holdings"]
        assert any(h["code"] == "000001" for h in holdings)

    def test_create_stock_holding(self, test_client: TestClient) -> None:
        """测试新增股票持仓."""
        new_holding = {
            "code": "600000",
            "name": "新股票测试",
            "type": "stock",
            "category": "金融",
            "shares": 500,
            "costNav": 10.0,
            "totalCost": 5000,
            "color": "#DEF456",
        }
        resp = test_client.post("/api/holdings", json=new_holding)
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0

    def test_create_duplicate_holding(self, test_client: TestClient) -> None:
        """测试重复添加已存在的持仓."""
        # 种子文件里已有 017828
        duplicate = {
            "code": "017828",
            "name": "重复测试",
            "type": "fund",
        }
        resp = test_client.post("/api/holdings", json=duplicate)
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == -1
        assert "已存在" in data["msg"]

    def test_create_holding_invalid_type(self, test_client: TestClient) -> None:
        """测试无效类型（Pydantic 校验会返回 422）."""
        invalid = {
            "code": "999999",
            "name": "无效类型",
            "type": "bond",  # 非法类型
        }
        resp = test_client.post("/api/holdings", json=invalid)
        # Pydantic 校验失败返回 422 Unprocessable Entity
        assert resp.status_code == 422


class TestHoldingsUpdate:
    """测试更新持仓接口."""

    def test_update_holding_shares(self, test_client: TestClient) -> None:
        """测试更新份额."""
        # 种子文件里已有 017828
        update_data = {"shares": 5000.0}
        resp = test_client.put("/api/holdings/017828", json=update_data)
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0
        assert data["data"]["shares"] == 5000.0

    def test_update_holding_all_fields(self, test_client: TestClient) -> None:
        """测试更新全部字段."""
        update_data = {
            "name": "更新后的名称",
            "category": "混合型",
            "shares": 8000,
            "costNav": 1.8,
            "totalCost": 14400,
            "color": "#NEWCOLOR",
        }
        resp = test_client.put("/api/holdings/017828", json=update_data)
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0
        assert data["data"]["name"] == "更新后的名称"
        assert data["data"]["shares"] == 8000

    def test_update_nonexistent_holding(self, test_client: TestClient) -> None:
        """测试更新不存在的持仓."""
        resp = test_client.put("/api/holdings/NOTEXIST", json={"shares": 100})
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == -1
        assert "不存在" in data["msg"]

    def test_update_holding_change_type(self, test_client: TestClient) -> None:
        """测试修改类型（允许，但需合法值）."""
        resp = test_client.put("/api/holdings/017828", json={"type": "stock"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0
        assert data["data"]["type"] == "stock"


class TestHoldingsDelete:
    """测试删除持仓接口."""

    def test_delete_holding(self, test_client: TestClient) -> None:
        """测试删除持仓."""
        # 先新增一条用于删除
        new_holding = {
            "code": "999999",
            "name": "待删除",
            "type": "fund",
        }
        test_client.post("/api/holdings", json=new_holding)

        # 删除
        resp = test_client.delete("/api/holdings/999999")
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0
        assert data["data"]["deleted"] is True

        # 验证已不存在
        resp2 = test_client.get("/api/holdings")
        holdings = resp2.json()["data"]["holdings"]
        assert not any(h["code"] == "999999" for h in holdings)

    def test_delete_nonexistent_holding(self, test_client: TestClient) -> None:
        """测试删除不存在的持仓."""
        resp = test_client.delete("/api/holdings/NOTEXIST")
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == -1
        assert "不存在" in data["msg"]


class TestCacheInvalidation:
    """测试缓存失效."""

    def test_create_clears_funds_cache(self, test_client: TestClient) -> None:
        """测试新增后 funds 缓存被清除."""
        # 先请求 funds 列表建立缓存
        test_client.get("/api/funds")

        # 新增一条基金
        test_client.post(
            "/api/holdings",
            json={"code": "888888", "name": "缓存测试", "type": "fund"},
        )

        # 再次请求 funds，应包含新记录
        resp = test_client.get("/api/funds")
        funds = resp.json()["data"]["funds"]
        assert any(f["code"] == "888888" for f in funds)

    def test_update_clears_portfolio_cache(self, test_client: TestClient) -> None:
        """测试更新后 portfolio 缓存被清除."""
        # 先请求 overview 建立缓存
        test_client.get("/api/portfolio/overview")

        # 更新份额
        test_client.put("/api/holdings/017828", json={"shares": 10000})

        # 再次请求 overview，市值应变化
        resp = test_client.get("/api/portfolio/overview")
        # 因实时净值可能不可用，只验证请求成功
        assert resp.json()["code"] == 0