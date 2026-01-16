import pytest
import math
from datetime import datetime
from fastapi.testclient import TestClient

from src.calculator import Calculator
from src.advanced_calculator import AdvancedCalculator
from src.operations import Operations
from src.validators import Validators
from src.statistics import Statistics
from src.geometry import Geometry
from src.trigonometry import Trigonometry
from src.database import Database, CalculationRepository, CalculationRecord
from src.services import CalculatorService, AdvancedCalculatorService
from src.api import init_app


@pytest.fixture
def database():
    db = Database(":memory:")
    db.connect()
    db.init_schema()
    yield db
    db.disconnect()


@pytest.fixture
def repository(database):
    return CalculationRepository(database)


@pytest.fixture
def calculator():
    return Calculator()


@pytest.fixture
def advanced_calculator():
    return AdvancedCalculator()


@pytest.fixture
def calculator_service(calculator, repository):
    return CalculatorService(calculator, repository)


@pytest.fixture
def advanced_service(advanced_calculator, repository):
    return AdvancedCalculatorService(advanced_calculator, repository)


@pytest.fixture
def api_client():
    app = init_app(":memory:")
    client = TestClient(app)
    yield client


class TestCalculatorOperationsValidatorsIntegration:
    
    def test_add_validates_and_calculates_correctly(self, calculator):
        a, b = 10.5, 20.3
        expected = 30.8
        result = calculator.add(a, b)
        assert result == expected
    
    def test_divide_validates_then_raises_on_zero(self, calculator):
        a, b = 10.0, 0.0
        with pytest.raises(ZeroDivisionError, match="Деление на ноль недопустимо"):
            calculator.divide(a, b)
    
    def test_invalid_input_stops_at_validation(self, calculator):
        a, b = "not a number", 5
        with pytest.raises(ValueError, match="Ожидалось число"):
            calculator.add(a, b)
    
    def test_nan_input_rejected_by_validator(self, calculator):
        with pytest.raises(ValueError, match="Число не может быть NaN"):
            calculator.multiply(math.nan, 5)
    
    def test_infinity_input_rejected_by_validator(self, calculator):
        with pytest.raises(ValueError, match="Число не может быть бесконечным"):
            calculator.subtract(math.inf, 10)


class TestServiceCalculatorRepositoryIntegration:
    
    def test_add_calculates_and_saves_to_database(self, calculator_service, repository):
        a, b = 15.0, 25.0
        expected_result = 40.0
        
        response = calculator_service.add(a, b)
        
        assert response["result"] == expected_result
        assert response["record_id"] is not None
        
        saved_record = repository.get_by_id(response["record_id"])
        assert saved_record is not None
        assert saved_record.operation == "add"
        assert saved_record.result == expected_result
        assert "15.0, 25.0" in saved_record.operands
    
    def test_multiple_operations_saved_in_order(self, calculator_service, repository):
        calculator_service.add(1, 2)
        calculator_service.multiply(3, 4)
        calculator_service.divide(10, 2)
        
        history = repository.get_all()
        assert len(history) == 3
        
        assert history[0].operation == "divide"
        assert history[1].operation == "multiply"
        assert history[2].operation == "add"
    
    def test_failed_calculation_not_saved(self, calculator_service, repository):
        initial_count = repository.count()
        
        with pytest.raises(ZeroDivisionError):
            calculator_service.divide(10, 0)
        
        assert repository.count() == initial_count
    
    def test_get_history_returns_all_calculations(self, calculator_service):
        calculator_service.add(1, 1)
        calculator_service.subtract(5, 3)
        calculator_service.sqrt(16)
        
        history = calculator_service.get_history()
        
        assert len(history) == 3
        operations = [h["operation"] for h in history]
        assert "add" in operations
        assert "subtract" in operations
        assert "sqrt" in operations
    
    def test_get_statistics_aggregates_correctly(self, calculator_service):
        calculator_service.add(10, 10)
        calculator_service.add(5, 5)
        calculator_service.multiply(2, 3)
        
        stats = calculator_service.get_statistics()
        
        assert stats["total_calculations"] == 3
        assert stats["operations_count"]["add"] == 2
        assert stats["operations_count"]["multiply"] == 1
        assert stats["average_result"] == (20 + 10 + 6) / 3


class TestRepositoryDatabaseIntegration:
    
    def test_save_and_retrieve_record(self, repository):
        record = CalculationRecord(
            id=None,
            operation="test_op",
            operands="1, 2, 3",
            result=6.0,
            timestamp=datetime.now()
        )
        
        saved = repository.save(record)
        retrieved = repository.get_by_id(saved.id)
        
        assert retrieved is not None
        assert retrieved.id == saved.id
        assert retrieved.operation == "test_op"
        assert retrieved.operands == "1, 2, 3"
        assert retrieved.result == 6.0
    
    def test_get_by_operation_filters_correctly(self, repository):
        for i in range(3):
            repository.save(CalculationRecord(None, "add", f"{i}", float(i), datetime.now()))
        for i in range(2):
            repository.save(CalculationRecord(None, "multiply", f"{i}", float(i), datetime.now()))
        
        add_records = repository.get_by_operation("add")
        multiply_records = repository.get_by_operation("multiply")
        
        assert len(add_records) == 3
        assert len(multiply_records) == 2
        assert all(r.operation == "add" for r in add_records)
    
    def test_delete_all_clears_database(self, repository):
        for i in range(5):
            repository.save(CalculationRecord(None, "add", f"{i}", float(i), datetime.now()))
        assert repository.count() == 5
        
        deleted = repository.delete_all()
        
        assert deleted == 5
        assert repository.count() == 0
    
    def test_database_connection_required(self):
        db = Database(":memory:")
        repo = CalculationRepository(db)
        
        with pytest.raises(RuntimeError, match="База данных не подключена"):
            repo.save(CalculationRecord(None, "add", "1, 2", 3.0, datetime.now()))


class TestAPIFullStackIntegration:
    
    def test_api_add_returns_result_and_saves(self, api_client):
        response = api_client.post("/api/add", json={"a": 10.5, "b": 20.5})
        
        assert response.status_code == 200
        data = response.json()
        assert data["result"] == 31.0
        assert data["record_id"] is not None
        
        history_response = api_client.get("/api/history")
        assert history_response.status_code == 200
        history = history_response.json()
        assert any(h["result"] == 31.0 for h in history)
    
    def test_api_division_by_zero_returns_400(self, api_client):
        response = api_client.post("/api/divide", json={"a": 10, "b": 0})
        
        assert response.status_code == 400
        assert "Деление на ноль" in response.json()["detail"]
    
    def test_api_invalid_input_returns_400(self, api_client):
        response = api_client.post("/api/add", json={"a": "invalid", "b": 5})
        assert response.status_code == 422
    
    def test_api_statistics_endpoint_works(self, api_client):
        api_client.post("/api/add", json={"a": 10, "b": 10})
        api_client.post("/api/multiply", json={"a": 5, "b": 5})
        
        response = api_client.get("/api/stats")
        
        assert response.status_code == 200
        stats = response.json()
        assert stats["total_calculations"] == 2
        assert stats["operations_count"]["add"] == 1
        assert stats["operations_count"]["multiply"] == 1
    
    def test_api_get_calculation_by_id(self, api_client):
        add_response = api_client.post("/api/add", json={"a": 100, "b": 200})
        record_id = add_response.json()["record_id"]
        
        response = api_client.get(f"/api/history/{record_id}")
        
        assert response.status_code == 200
        record = response.json()
        assert record["id"] == record_id
        assert record["result"] == 300.0
        assert record["operation"] == "add"
    
    def test_api_nonexistent_record_returns_404(self, api_client):
        response = api_client.get("/api/history/99999")
        
        assert response.status_code == 404
        assert "не найдена" in response.json()["detail"]
    
    def test_api_clear_history(self, api_client):
        api_client.post("/api/add", json={"a": 1, "b": 1})
        api_client.post("/api/add", json={"a": 2, "b": 2})
        
        delete_response = api_client.delete("/api/history")
        
        assert delete_response.status_code == 200
        assert delete_response.json()["deleted_count"] == 2
        
        history_response = api_client.get("/api/history")
        assert history_response.json() == []


class TestAdvancedCalculatorModulesIntegration:
    
    def test_mean_integrates_validators_and_statistics(self, advanced_calculator):
        numbers = [10, 20, 30, 40, 50]
        expected = 30.0
        result = advanced_calculator.mean(numbers)
        assert result == expected
    
    def test_mean_with_invalid_data_fails_at_validation(self, advanced_calculator):
        numbers = [1, 2, "three", 4]
        with pytest.raises(ValueError, match="Ожидалось число"):
            advanced_calculator.mean(numbers)
    
    def test_circle_area_integrates_validators_and_geometry(self, advanced_calculator):
        radius = 5.0
        expected = math.pi * 25
        result = advanced_calculator.circle_area(radius)
        assert result == expected
    
    def test_circle_area_negative_radius_fails(self, advanced_calculator):
        with pytest.raises(ValueError, match="Радиус не может быть отрицательным"):
            advanced_calculator.circle_area(-5)
    
    def test_sin_integrates_validators_and_trigonometry(self, advanced_calculator):
        angle = 90.0
        expected = 1.0
        result = advanced_calculator.sin(angle)
        assert abs(result - expected) < 1e-10
    
    def test_standard_deviation_calculation(self, advanced_calculator):
        numbers = [2, 4, 4, 4, 5, 5, 7, 9]
        expected = 2.138
        result = advanced_calculator.standard_deviation(numbers)
        assert abs(result - expected) < 0.01
    
    def test_law_of_cosines_integration(self, advanced_calculator):
        side_a, side_b, angle_c = 3.0, 4.0, 90.0
        expected = 5.0
        result = advanced_calculator.law_of_cosines(side_a, side_b, angle_c)
        assert abs(result - expected) < 1e-10


class TestAdvancedAPIIntegration:
    
    def test_api_statistics_mean(self, api_client):
        response = api_client.post(
            "/api/statistics/mean", 
            json={"numbers": [10, 20, 30, 40, 50]}
        )
        assert response.status_code == 200
        assert response.json()["result"] == 30.0
    
    def test_api_geometry_circle_area(self, api_client):
        response = api_client.post("/api/geometry/circle-area", json={"value": 5.0})
        assert response.status_code == 200
        expected = math.pi * 25
        assert abs(response.json()["result"] - expected) < 1e-10
    
    def test_api_trigonometry_sin(self, api_client):
        response = api_client.post("/api/trigonometry/sin", json={"value": 90.0})
        assert response.status_code == 200
        assert abs(response.json()["result"] - 1.0) < 1e-10
    
    def test_api_empty_list_returns_error(self, api_client):
        response = api_client.post("/api/statistics/mean", json={"numbers": []})
        assert response.status_code == 400
        assert "пустым" in response.json()["detail"]
