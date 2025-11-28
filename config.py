# config.py

# Performance thresholds (in milliseconds)
PERFORMANCE_THRESHOLDS = {
    'medium': 500,
    'high': 1000,
    'critical': 2000
}

# Error rate thresholds (in percentage)
ERROR_RATE_THRESHOLDS = {
    'medium': 5.0,
    'high': 10.0,
    'critical': 15.0
}

# Rate limiting configuration
RATE_LIMIT_CONFIG = {
    "rate_limits": {
        "per_user": {
            "requests_per_minute": 100,
            "requests_per_hour": 1000
        },
        "per_endpoint": {
            "requests_per_minute": 500,
            "requests_per_hour": 5000
        }
    }
}

# Cost estimation configuration (USD)
COST_CONFIG = {
    "cost_per_request": 0.0001,
    "cost_per_millisecond": 0.000002,
    "memory_costs": {
        "0-1KB": 0.00001,
        "1-10KB": 0.00005,
        "10KB+": 0.0001
    }
}

# Caching analysis thresholds
CACHING_THRESHOLDS = {
    'min_requests': 100,
    'get_request_ratio': 0.8,
    'max_error_rate': 2.0
}