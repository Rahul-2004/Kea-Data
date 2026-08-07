import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

# Mock settings so pipeline build doesn't fail if we don't have mistral key
with patch("core.config.get_settings") as mock_get_settings, \
     patch("core.pipeline.CanonicalPipeline.build") as mock_build:
    mock_get_settings.return_value = MagicMock()
    mock_build.return_value = MagicMock()
    
    from api.app import app

client = TestClient(app, raise_server_exceptions=False)

def test_query_validation_empty_question():
    response = client.post("/api/query", json={"question": "   "})
    assert response.status_code == 400
    assert response.json()["detail"] == "Question cannot be empty"

def test_query_validation_missing_question():
    response = client.post("/api/query", json={})
    assert response.status_code == 422

@patch("api.app.pipeline")
def test_query_success(mock_pipeline):
    mock_retrieval = MagicMock()
    mock_retrieval.answerability.answerable = True
    mock_retrieval.dataset = "logistics"
    mock_candidate = MagicMock()
    mock_candidate.table_id = "logistics.carriers"
    mock_retrieval.tables = [mock_candidate]
    
    mock_pipeline.retriever.retrieve.return_value = mock_retrieval
    mock_context = MagicMock()
    mock_pipeline.context_builder.build.return_value = mock_context
    
    mock_plan = MagicMock()
    mock_plan.validation = MagicMock()
    mock_plan.validation.semantic_fatal_errors = []
    mock_plan.validation.errors = []
    mock_plan.validation.warnings = []
    mock_plan.parsed_plan = MagicMock()
    mock_plan.raw_response = "{}"
    mock_plan.parse_error = None
    mock_pipeline.planner.plan.return_value = mock_plan
    
    mock_result = MagicMock()
    mock_result.sql = "SELECT * FROM carriers;"
    mock_result.generator_mode = "valid_plan"
    mock_result.cited_tables = ["carriers"]
    mock_result.cited_columns = ["*"]
    mock_pipeline.generator.generate.return_value = mock_result
    
    mock_pipeline.settings = MagicMock()
    mock_pipeline.settings.database_url = "sqlite:///:memory:"
    mock_pipeline.settings.statement_timeout_ms = 1000
    mock_pipeline.settings.max_result_rows = 10
    
    with patch("api.app.SQLValidator") as mock_validator_class, \
         patch("api.app.execute_read_only") as mock_execute:
        
        mock_validator = MagicMock()
        mock_validator.validate.return_value = MagicMock(errors=[])
        mock_validator.validate_contract.return_value = MagicMock(valid=True)
        mock_validator_class.return_value = mock_validator
        
        mock_execution = MagicMock()
        mock_execution.blocked = False
        mock_execution.database_error = None
        mock_execution.rows = [{"id": 1, "name": "Carrier A"}]
        mock_execution.columns = ["id", "name"]
        mock_execute.return_value = mock_execution
        
        response = client.post("/api/query", json={"question": "show me carriers"})
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == "success"
        assert data["dataset"] == "logistics"
        assert "logistics.carriers" in data["tables"]
        assert data["sql"] == "SELECT * FROM carriers;"
        assert len(data["rows"]) == 1
        
        mock_pipeline.retriever.retrieve.assert_called_once()
        mock_pipeline.planner.plan.assert_called_once()
        mock_pipeline.generator.generate.assert_called_once()
        mock_execute.assert_called_once()

@patch("api.app.pipeline")
def test_query_unresolved(mock_pipeline):
    mock_retrieval = MagicMock()
    mock_retrieval.answerability.answerable = False
    mock_retrieval.answerability.reason = "No material question concepts occur in the routed schema or its columns."
    mock_pipeline.retriever.retrieve.return_value = mock_retrieval
    
    response = client.post("/api/query", json={"question": "something unknown"})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "unresolved"
    assert data["reason"] == mock_retrieval.answerability.reason

@patch("api.app.pipeline")
def test_query_backend_exception_translates(mock_pipeline):
    mock_pipeline.retriever.retrieve.side_effect = Exception("Database connection failed")
    
    response = client.post("/api/query", json={"question": "fail please"})
    assert response.status_code == 500
