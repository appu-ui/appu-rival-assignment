import unittest
import json
import os
from function import analyze_api_logs


class TestAPILogAnalyzer(unittest.TestCase):

    def setUp(self):
        """Set up test data before each test."""
        # Use the sample file from the root directory
        sample_file_path = 'sample_test_data_small.json'
        if os.path.exists(sample_file_path):
            with open(sample_file_path, 'r') as f:
                self.sample_logs = json.load(f)
        else:
            # Fallback: create minimal test data
            self.sample_logs = [
                {
                    "timestamp": "2025-01-15T10:00:00Z",
                    "endpoint": "/api/users",
                    "method": "GET",
                    "response_time_ms": 120,
                    "status_code": 200,
                    "user_id": "user_001",
                    "request_size_bytes": 256,
                    "response_size_bytes": 1024
                }
            ]

    def test_summary_statistics(self):
        """Test that summary statistics are calculated correctly."""
        result = analyze_api_logs(self.sample_logs)
        summary = result['summary']

        self.assertGreater(summary['total_requests'], 0)
        self.assertGreaterEqual(summary['avg_response_time_ms'], 0)
        self.assertGreaterEqual(summary['error_rate_percentage'], 0)
        self.assertLessEqual(summary['error_rate_percentage'], 100)

        # Check time range format
        self.assertIn('start', summary['time_range'])
        self.assertIn('end', summary['time_range'])

    def test_endpoint_stats_structure(self):
        """Test that endpoint statistics have correct structure."""
        result = analyze_api_logs(self.sample_logs)
        endpoint_stats = result['endpoint_stats']

        self.assertGreater(len(endpoint_stats), 0)

        for stat in endpoint_stats:
            self.assertIn('endpoint', stat)
            self.assertIn('request_count', stat)
            self.assertIn('avg_response_time_ms', stat)
            self.assertIn('slowest_request_ms', stat)
            self.assertIn('fastest_request_ms', stat)
            self.assertIn('error_count', stat)
            self.assertIn('most_common_status', stat)

            # Validate data integrity
            self.assertGreater(stat['request_count'], 0)
            self.assertGreaterEqual(stat['avg_response_time_ms'], stat['fastest_request_ms'])
            self.assertLessEqual(stat['avg_response_time_ms'], stat['slowest_request_ms'])
            self.assertGreaterEqual(stat['error_count'], 0)
            self.assertLessEqual(stat['error_count'], stat['request_count'])

    def test_performance_issue_detection(self):
        """Test performance issue detection."""
        result = analyze_api_logs(self.sample_logs)
        performance_issues = result['performance_issues']

        # Check that issues have correct structure if any exist
        for issue in performance_issues:
            self.assertIn('type', issue)
            self.assertIn('endpoint', issue)
            self.assertIn('severity', issue)

            if issue['type'] == 'slow_endpoint':
                self.assertIn('avg_response_time_ms', issue)
                self.assertIn('threshold_ms', issue)
            elif issue['type'] == 'high_error_rate':
                self.assertIn('error_rate_percentage', issue)

    def test_error_rate_detection(self):
        """Test error rate detection."""
        result = analyze_api_logs(self.sample_logs)

        # Check that error counting works
        endpoint_stats = result['endpoint_stats']
        for stat in endpoint_stats:
            self.assertGreaterEqual(stat['error_count'], 0)
            self.assertLessEqual(stat['error_count'], stat['request_count'])

    def test_recommendations_generation(self):
        """Test that actionable recommendations are generated."""
        result = analyze_api_logs(self.sample_logs)
        recommendations = result['recommendations']

        # Recommendations should be strings
        for rec in recommendations:
            self.assertIsInstance(rec, str)
            self.assertGreater(len(rec), 0)

    def test_hourly_distribution(self):
        """Test hourly distribution calculation."""
        result = analyze_api_logs(self.sample_logs)
        hourly_dist = result['hourly_distribution']

        # Should be a dictionary
        self.assertIsInstance(hourly_dist, dict)

        # All values should be positive integers
        for hour, count in hourly_dist.items():
            self.assertIsInstance(hour, str)
            self.assertIsInstance(count, int)
            self.assertGreaterEqual(count, 0)

    def test_top_users_calculation(self):
        """Test top users by request count."""
        result = analyze_api_logs(self.sample_logs)
        top_users = result['top_users_by_requests']

        # Should be a list
        self.assertIsInstance(top_users, list)

        # Each user entry should have correct structure
        for user in top_users:
            self.assertIn('user_id', user)
            self.assertIn('request_count', user)
            self.assertGreater(user['request_count'], 0)

    def test_cost_analysis_structure(self):
        """Test cost analysis output structure."""
        result = analyze_api_logs(self.sample_logs)
        cost_analysis = result['cost_analysis']

        # Cost analysis should be present
        self.assertIn('total_cost_usd', cost_analysis)
        self.assertIn('cost_breakdown', cost_analysis)
        self.assertIn('cost_by_endpoint', cost_analysis)
        self.assertIn('optimization_potential_usd', cost_analysis)

        # Cost breakdown should have required fields
        breakdown = cost_analysis['cost_breakdown']
        self.assertIn('request_costs', breakdown)
        self.assertIn('execution_costs', breakdown)
        self.assertIn('memory_costs', breakdown)

        # Endpoint costs should have correct structure
        for endpoint_cost in cost_analysis['cost_by_endpoint']:
            self.assertIn('endpoint', endpoint_cost)
            self.assertIn('total_cost', endpoint_cost)
            self.assertIn('cost_per_request', endpoint_cost)

    def test_rate_limit_analysis_structure(self):
        """Test rate limit analysis output structure."""
        result = analyze_api_logs(self.sample_logs)
        rate_limits = result['rate_limit_violations']

        # Rate limit analysis should be present
        self.assertIn('user_violations', rate_limits)
        self.assertIn('endpoint_violations', rate_limits)
        self.assertIn('total_violations', rate_limits)

        # Should be lists
        self.assertIsInstance(rate_limits['user_violations'], list)
        self.assertIsInstance(rate_limits['endpoint_violations'], list)

        # Total violations should be non-negative
        self.assertGreaterEqual(rate_limits['total_violations'], 0)

    def test_data_integrity(self):
        """Test that all calculated values maintain data integrity."""
        result = analyze_api_logs(self.sample_logs)

        # Total requests should match sum of endpoint requests
        total_from_endpoints = sum(ep['request_count'] for ep in result['endpoint_stats'])
        self.assertEqual(result['summary']['total_requests'], total_from_endpoints)

    def test_response_consistency(self):
        """Test that response structure is consistent."""
        result = analyze_api_logs(self.sample_logs)

        # Check that all required top-level keys are present
        required_keys = {
            'summary', 'endpoint_stats', 'performance_issues',
            'recommendations', 'hourly_distribution', 'top_users_by_requests',
            'cost_analysis', 'rate_limit_violations'
        }
        self.assertEqual(set(result.keys()), required_keys)


if __name__ == '__main__':
    unittest.main()