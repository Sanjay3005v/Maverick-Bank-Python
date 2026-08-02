import logging
import pytest
from middleware.logging_middleware import LoggingMiddleware

def test_logging_middleware(caplog):
    logger = LoggingMiddleware(logger_name="TestLogger")
    
    @logger
    def sample_function(x, y):
        return x + y
        
    with caplog.at_level(logging.INFO):
        res = sample_function(2, 3)
        assert res == 5
        
    assert any("ENTER - Function: sample_function" in record.message for record in caplog.records)
    assert any("EXIT - Function: sample_function" in record.message for record in caplog.records)

def test_logging_middleware_error(caplog):
    logger = LoggingMiddleware(logger_name="TestLogger")
    
    @logger
    def sample_error_function():
        raise ValueError("test error")
        
    with pytest.raises(ValueError):
        with caplog.at_level(logging.ERROR):
            sample_error_function()
        
    assert any("ERROR - Function: sample_error_function" in record.message for record in caplog.records)
