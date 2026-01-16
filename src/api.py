import os
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from .calculator import Calculator
from .advanced_calculator import AdvancedCalculator
from .database import Database, CalculationRepository
from .services import CalculatorService, AdvancedCalculatorService


class TwoOperandsRequest(BaseModel):
    a: float
    b: float


class SingleOperandRequest(BaseModel):
    value: float


class NumbersListRequest(BaseModel):
    numbers: List[float]


class CalculationResponse(BaseModel):
    result: float
    record_id: int


class HistoryResponse(BaseModel):
    id: int
    operation: str
    operands: str
    result: float
    timestamp: str


class StatisticsResponse(BaseModel):
    total_calculations: int
    operations_count: dict
    average_result: Optional[float]


_database: Optional[Database] = None
_service: Optional[AdvancedCalculatorService] = None


def init_app(db_path: str = ":memory:", static_dir: str = None) -> FastAPI:
    global _database, _service
    
    app = FastAPI(
        title="Calculator API",
        description="REST API для расширенного калькулятора",
        version="1.0.0"
    )
    
    _database = Database(db_path)
    _database.connect()
    _database.init_schema()
    
    calculator = AdvancedCalculator()
    repository = CalculationRepository(_database)
    _service = AdvancedCalculatorService(calculator, repository)
    
    @app.on_event("shutdown")
    def shutdown():
        if _database:
            _database.disconnect()
    
    @app.get("/", tags=["UI"])
    async def root():
        static_path = static_dir or os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
        return FileResponse(os.path.join(static_path, "index.html"))
    
    @app.post("/api/add", response_model=CalculationResponse, tags=["Basic Operations"])
    async def add(request: TwoOperandsRequest):
        try:
            return _service.add(request.a, request.b)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @app.post("/api/subtract", response_model=CalculationResponse, tags=["Basic Operations"])
    async def subtract(request: TwoOperandsRequest):
        try:
            return _service.subtract(request.a, request.b)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @app.post("/api/multiply", response_model=CalculationResponse, tags=["Basic Operations"])
    async def multiply(request: TwoOperandsRequest):
        try:
            return _service.multiply(request.a, request.b)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @app.post("/api/divide", response_model=CalculationResponse, tags=["Basic Operations"])
    async def divide(request: TwoOperandsRequest):
        try:
            return _service.divide(request.a, request.b)
        except ZeroDivisionError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @app.post("/api/power", response_model=CalculationResponse, tags=["Basic Operations"])
    async def power(request: TwoOperandsRequest):
        try:
            return _service.power(request.a, request.b)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @app.post("/api/sqrt", response_model=CalculationResponse, tags=["Basic Operations"])
    async def sqrt(request: SingleOperandRequest):
        try:
            return _service.sqrt(request.value)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @app.post("/api/statistics/mean", response_model=CalculationResponse, tags=["Statistics"])
    async def mean(request: NumbersListRequest):
        try:
            return _service.mean(request.numbers)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @app.post("/api/statistics/median", response_model=CalculationResponse, tags=["Statistics"])
    async def median(request: NumbersListRequest):
        try:
            return _service.median(request.numbers)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @app.post("/api/statistics/std", response_model=CalculationResponse, tags=["Statistics"])
    async def standard_deviation(request: NumbersListRequest):
        try:
            return _service.standard_deviation(request.numbers)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @app.post("/api/geometry/circle-area", response_model=CalculationResponse, tags=["Geometry"])
    async def circle_area(request: SingleOperandRequest):
        try:
            return _service.circle_area(request.value)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @app.post("/api/geometry/triangle-area", response_model=CalculationResponse, tags=["Geometry"])
    async def triangle_area(request: TwoOperandsRequest):
        try:
            return _service.triangle_area(request.a, request.b)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @app.post("/api/trigonometry/sin", response_model=CalculationResponse, tags=["Trigonometry"])
    async def sin(request: SingleOperandRequest):
        try:
            return _service.sin(request.value)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @app.post("/api/trigonometry/cos", response_model=CalculationResponse, tags=["Trigonometry"])
    async def cos(request: SingleOperandRequest):
        try:
            return _service.cos(request.value)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @app.get("/api/history", response_model=List[HistoryResponse], tags=["History"])
    async def get_history():
        return _service.get_history()
    
    @app.get("/api/history/{record_id}", response_model=HistoryResponse, tags=["History"])
    async def get_calculation(record_id: int):
        record = _service.get_calculation_by_id(record_id)
        if not record:
            raise HTTPException(status_code=404, detail="Запись не найдена")
        return record
    
    @app.get("/api/history/operation/{operation}", response_model=List[HistoryResponse], tags=["History"])
    async def get_history_by_operation(operation: str):
        return _service.get_history_by_operation(operation)
    
    @app.delete("/api/history", tags=["History"])
    async def clear_history():
        deleted = _service.clear_history()
        return {"deleted_count": deleted}
    
    @app.get("/api/stats", response_model=StatisticsResponse, tags=["History"])
    async def get_statistics():
        return _service.get_statistics()
    
    return app


def get_service() -> AdvancedCalculatorService:
    if not _service:
        raise RuntimeError("Приложение не инициализировано")
    return _service


def get_database() -> Database:
    if not _database:
        raise RuntimeError("Приложение не инициализировано")
    return _database


app = init_app()
