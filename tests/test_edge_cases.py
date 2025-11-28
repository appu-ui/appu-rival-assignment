import unittest
import json
from function import analyze_api_logs


class TestEdgeCases(unittest.TestCase):

    def test_empty_array(self):
        """Test with empty input array."""
        result = analyze_api_logs([])
        self.assertEqual(result['summary']['total_requests'], 0)
        self.assertEqual(result['endpoint_stats'], [])
        self.assertEqual(result['performance_issues'], [])
        self.assertEqual(result['recommendations'], [])
        self.assertEqual(result['hourly_distribution'], {})
        self.assertEqual(result['top_users_by_requests'], [])
        # Check that cost analysis and rate limiting are present but empty
        self.assertIn('cost_analysis', result)
        self.assertIn('rate_limit_violations', result)

    def test_none_input(self):
        """Test with None input."""
        result = analyze_api_logs(None)
        self.assertEqual(result['summary']['total_requests'], 0)

    def test_single_log_entry(self):
        """Test with only one log entry."""
        single_log = [{
            "timestamp": "2025-01-15T10:00:00Z",
            "endpoint": "/api/test",
            "method": "GET",
            "response_time_ms": 100,
            "status_code": 200,
            "user_id": "user_001",
            "request_size_bytes": 256,
            "response_size_bytes": 1024
        }]

        result = analyze_api_logs(single_log)
        self.assertEqual(result['summary']['total_requests'], 1)
        self.assertEqual(len(result['endpoint_stats']), 1)
        self.assertEqual(result['endpoint_stats'][0]['endpoint'], "/api/test")
        self.assertEqual(result['endpoint_stats'][0]['request_count'], 1)
        self.assertEqual(result['endpoint_stats'][0]['avg_response_time_ms'], 100)
        self.assertEqual(result['endpoint_stats'][0]['slowest_request_ms'], 100)
        self.assertEqual(result['endpoint_stats'][0]['fastest_request_ms'], 100)
        self.assertEqual(result['endpoint_stats'][0]['error_count'], 0)

    def test_missing_required_fields(self):
        """Test logs with missing required fields."""
        incomplete_logs = [
            {
                "timestamp": "2025-01-15T10:00:00Z",
                "endpoint": "/api/test",
                # Missing method, response_time_ms, etc.
            },
            {
                "timestamp": "2025-01-15T10:01:00Z",
                "endpoint": "/api/test2",
                "method": "GET",
                "response_time_ms": 100,
                "status_code": 200,
                "user_id": "user_001",
                "request_size_bytes": 256,
                "response_size_bytes": 1024
            }
        ]

        result = analyze_api_logs(incomplete_logs)
        # Should only process the complete log
        self.assertEqual(result['summary']['total_requests'], 1)
        self.assertEqual(result['endpoint_stats'][0]['endpoint'], "/api/test2")

    def test_invalid_timestamps(self):
        """Test logs with invalid timestamp formats."""
        invalid_timestamp_logs = [
            {
                "timestamp": "not-a-timestamp",
                "endpoint": "/api/test",
                "method": "GET",
                "response_time_ms": 100,
                "status_code": 200,
                "user_id": "user_001",
                "request_size_bytes": 256,
                "response_size_bytes": 1024
            }
        ]

        result = analyze_api_logs(invalid_timestamp_logs)
        self.assertEqual(result['summary']['total_requests'], 0)

    def test_negative_values(self):
        """Test logs with negative values where they shouldn't be."""
        negative_value_logs = [
            {
                "timestamp": "2025-01-15T10:00:00Z",
                "endpoint": "/api/test",
                "method": "GET",
                "response_time_ms": -100,  # Negative response time
                "status_code": 200,
                "user_id": "user_001",
                "request_size_bytes": 256,
                "response_size_bytes": 1024
            }
        ]

        result = analyze_api_logs(negative_value_logs)
        self.assertEqual(result['summary']['total_requests'], 0)

    def test_zero_values(self):
        """Test logs with zero values."""
        zero_value_logs = [
            {
                "timestamp": "2025-01-15T10:00:00Z",
                "endpoint": "/api/test",
                "method": "GET",
                "response_time_ms": 0,  # Zero response time
                "status_code": 200,
                "user_id": "user_001",
                "request_size_bytes": 0,  # Zero request size
                "response_size_bytes": 0  # Zero response size
            }
        ]

        result = analyze_api_logs(zero_value_logs)
        self.assertEqual(result['summary']['total_requests'], 1)
        self.assertEqual(result['endpoint_stats'][0]['fastest_request_ms'], 0)
        self.assertEqual(result['endpoint_stats'][0]['slowest_request_ms'], 0)
        self.assertEqual(result['endpoint_stats'][0]['avg_response_time_ms'], 0)

    def test_very_large_values(self):
        """Test logs with very large numerical values."""
        large_value_logs = [
            {
                "timestamp": "2025-01-15T10:00:00Z",
                "endpoint": "/api/test",
                "method": "GET",
                "response_time_ms": 999999,  # Very large response time
                "status_code": 200,
                "user_id": "user_001",
                "request_size_bytes": 999999999,
                "response_size_bytes": 999999999
            }
        ]

        result = analyze_api_logs(large_value_logs)
        self.assertEqual(result['summary']['total_requests'], 1)
        self.assertEqual(result['endpoint_stats'][0]['slowest_request_ms'], 999999)
        self.assertEqual(result['endpoint_stats'][0]['fastest_request_ms'], 999999)
        self.assertEqual(result['endpoint_stats'][0]['avg_response_time_ms'], 999999)

    def test_mixed_valid_invalid_logs(self):
        """Test a mix of valid and invalid log entries."""
        mixed_logs = [
            # Valid log
            {
                "timestamp": "2025-01-15T10:00:00Z",
                "endpoint": "/api/valid",
                "method": "GET",
                "response_time_ms": 100,
                "status_code": 200,
                "user_id": "user_001",
                "request_size_bytes": 256,
                "response_size_bytes": 1024
            },
            # Invalid log (missing fields)
            {
                "timestamp": "2025-01-15T10:01:00Z",
                "endpoint": "/api/invalid"
            },
            # Valid log
            {
                "timestamp": "2025-01-15T10:02:00Z",
                "endpoint": "/api/valid2",
                "method": "POST",
                "response_time_ms": 200,
                "status_code": 201,
                "user_id": "user_002",
                "request_size_bytes": 512,
                "response_size_bytes": 2048
            }
        ]

        result = analyze_api_logs(mixed_logs)
        # Should only process the 2 valid logs
        self.assertEqual(result['summary']['total_requests'], 2)
        self.assertEqual(len(result['endpoint_stats']), 2)

    def test_all_error_status_codes(self):
        """Test logs with various error status codes."""
        error_logs = [
            {
                "timestamp": "2025-01-15T10:00:00Z",
                "endpoint": "/api/errors",
                "method": "GET",
                "response_time_ms": 100,
                "status_code": 400,  # Bad Request
                "user_id": "user_001",
                "request_size_bytes": 256,
                "response_size_bytes": 1024
            },
            {
                "timestamp": "2025-01-15T10:01:00Z",
                "endpoint": "/api/errors",
                "method": "GET",
                "response_time_ms": 100,
                "status_code": 404,  # Not Found
                "user_id": "user_002",
                "request_size_bytes": 256,
                "response_size_bytes": 1024
            },
            {
                "timestamp": "2025-01-15T10:02:00Z",
                "endpoint": "/api/errors",
                "method": "GET",
                "response_time_ms": 100,
                "status_code": 500,  # Internal Server Error
                "user_id": "user_003",
                "request_size_bytes": 256,
                "response_size_bytes": 1024
            }
        ]

        result = analyze_api_logs(error_logs)
        self.assertEqual(result['summary']['total_requests'], 3)
        endpoint_stats = result['endpoint_stats'][0]
        self.assertEqual(endpoint_stats['error_count'], 3)
        self.assertEqual(endpoint_stats['request_count'], 3)
        # Error rate should be 100%
        self.assertEqual(result['summary']['error_rate_percentage'], 100.0)

    def test_only_success_status_codes(self):
        """Test logs with only success status codes."""
        success_logs = [
            {
                "timestamp": "2025-01-15T10:00:00Z",
                "endpoint": "/api/success",
                "method": "GET",
                "response_time_ms": 100,
                "status_code": 200,
                "user_id": "user_001",
                "request_size_bytes": 256,
                "response_size_bytes": 1024
            },
            {
                "timestamp": "2025-01-15T10:01:00Z",
                "endpoint": "/api/success",
                "method": "POST",
                "response_time_ms": 150,
                "status_code": 201,
                "user_id": "user_002",
                "request_size_bytes": 512,
                "response_size_bytes": 2048
            }
        ]

        result = analyze_api_logs(success_logs)
        self.assertEqual(result['summary']['total_requests'], 2)
        self.assertEqual(result['summary']['error_rate_percentage'], 0)
        endpoint_stats = result['endpoint_stats'][0]
        self.assertEqual(endpoint_stats['error_count'], 0)


if __name__ == '__main__':
    unittest.main()