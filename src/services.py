from datetime import datetime
from typing import List, Optional

from .calculator import Calculator
from .advanced_calculator import AdvancedCalculator
from .database import Database, CalculationRepository, CalculationRecord


class CalculatorService:
    def __init__(self, calculator: Calculator, repository: CalculationRepository):
        self.calculator = calculator
        self.repository = repository
    
    def _save_calculation(self, operation: str, operands: str, result: float) -> CalculationRecord:
        record = CalculationRecord(
            id=None,
            operation=operation,
            operands=operands,
            result=result,
            timestamp=datetime.now()
        )
        return self.repository.save(record)
    
    def add(self, a: float, b: float) -> dict:
        result = self.calculator.add(a, b)
        record = self._save_calculation("add", f"{a}, {b}", result)
        return {"result": result, "record_id": record.id}
    
    def subtract(self, a: float, b: float) -> dict:
        result = self.calculator.subtract(a, b)
        record = self._save_calculation("subtract", f"{a}, {b}", result)
        return {"result": result, "record_id": record.id}
    
    def multiply(self, a: float, b: float) -> dict:
        result = self.calculator.multiply(a, b)
        record = self._save_calculation("multiply", f"{a}, {b}", result)
        return {"result": result, "record_id": record.id}
    
    def divide(self, a: float, b: float) -> dict:
        result = self.calculator.divide(a, b)
        record = self._save_calculation("divide", f"{a}, {b}", result)
        return {"result": result, "record_id": record.id}
    
    def power(self, base: float, exponent: float) -> dict:
        result = self.calculator.power(base, exponent)
        record = self._save_calculation("power", f"{base}, {exponent}", result)
        return {"result": result, "record_id": record.id}
    
    def sqrt(self, number: float) -> dict:
        result = self.calculator.sqrt(number)
        record = self._save_calculation("sqrt", str(number), result)
        return {"result": result, "record_id": record.id}
    
    def get_history(self) -> List[dict]:
        records = self.repository.get_all()
        return [record.to_dict() for record in records]
    
    def get_history_by_operation(self, operation: str) -> List[dict]:
        records = self.repository.get_by_operation(operation)
        return [record.to_dict() for record in records]
    
    def get_calculation_by_id(self, record_id: int) -> Optional[dict]:
        record = self.repository.get_by_id(record_id)
        return record.to_dict() if record else None
    
    def clear_history(self) -> int:
        return self.repository.delete_all()
    
    def get_statistics(self) -> dict:
        all_records = self.repository.get_all()
        
        if not all_records:
            return {
                "total_calculations": 0,
                "operations_count": {},
                "average_result": None
            }
        
        operations_count = {}
        total_result = 0.0
        
        for record in all_records:
            operations_count[record.operation] = operations_count.get(record.operation, 0) + 1
            total_result += record.result
        
        return {
            "total_calculations": len(all_records),
            "operations_count": operations_count,
            "average_result": total_result / len(all_records)
        }


class AdvancedCalculatorService(CalculatorService):
    def __init__(self, calculator: AdvancedCalculator, repository: CalculationRepository):
        super().__init__(calculator, repository)
        self.advanced_calculator = calculator
    
    def mean(self, numbers: List[float]) -> dict:
        result = self.advanced_calculator.mean(numbers)
        record = self._save_calculation("mean", str(numbers), result)
        return {"result": result, "record_id": record.id}
    
    def median(self, numbers: List[float]) -> dict:
        result = self.advanced_calculator.median(numbers)
        record = self._save_calculation("median", str(numbers), result)
        return {"result": result, "record_id": record.id}
    
    def standard_deviation(self, numbers: List[float]) -> dict:
        result = self.advanced_calculator.standard_deviation(numbers)
        record = self._save_calculation("standard_deviation", str(numbers), result)
        return {"result": result, "record_id": record.id}
    
    def circle_area(self, radius: float) -> dict:
        result = self.advanced_calculator.circle_area(radius)
        record = self._save_calculation("circle_area", str(radius), result)
        return {"result": result, "record_id": record.id}
    
    def triangle_area(self, base: float, height: float) -> dict:
        result = self.advanced_calculator.triangle_area(base, height)
        record = self._save_calculation("triangle_area", f"{base}, {height}", result)
        return {"result": result, "record_id": record.id}
    
    def sin(self, angle_degrees: float) -> dict:
        result = self.advanced_calculator.sin(angle_degrees)
        record = self._save_calculation("sin", str(angle_degrees), result)
        return {"result": result, "record_id": record.id}
    
    def cos(self, angle_degrees: float) -> dict:
        result = self.advanced_calculator.cos(angle_degrees)
        record = self._save_calculation("cos", str(angle_degrees), result)
        return {"result": result, "record_id": record.id}
