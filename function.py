import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from collections import defaultdict, Counter
import statistics

# Configuration constants
PERFORMANCE_THRESHOLDS = {
    'medium': 500,
    'high': 1000,
    'critical': 2000
}

ERROR_RATE_THRESHOLDS = {
    'medium': 5.0,
    'high': 10.0,
    'critical': 15.0
}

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

COST_CONFIG = {
    "cost_per_request": 0.0001,
    "cost_per_millisecond": 0.000002,
    "memory_costs": {
        "0-1KB": 0.00001,
        "1-10KB": 0.00005,
        "10KB+": 0.0001
    }
}


class APILogAnalyzer:
    def __init__(self):
        self.logs = []
        self.valid_logs = []

    def validate_log_entry(self, log_entry: Dict[str, Any]) -> bool:
        """Validate individual log entry for required fields and data types."""
        required_fields = [
            'timestamp', 'endpoint', 'method', 'response_time_ms',
            'status_code', 'user_id', 'request_size_bytes', 'response_size_bytes'
        ]

        # Check required fields
        for field in required_fields:
            if field not in log_entry:
                return False

        # Validate data types
        try:
            datetime.fromisoformat(log_entry['timestamp'].replace('Z', '+00:00'))
            int(log_entry['response_time_ms'])
            int(log_entry['status_code'])
            int(log_entry['request_size_bytes'])
            int(log_entry['response_size_bytes'])
        except (ValueError, TypeError):
            return False

        # Validate positive values
        if (log_entry['response_time_ms'] < 0 or
                log_entry['request_size_bytes'] < 0 or
                log_entry['response_size_bytes'] < 0):
            return False

        return True

    def parse_timestamp(self, timestamp_str: str) -> datetime:
        """Parse timestamp string to datetime object."""
        return datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))

    def analyze_api_logs(self, logs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Main function to analyze API logs and generate comprehensive analytics.

        Args:
            logs: List of API log entries

        Returns:
            Dictionary containing comprehensive analytics
        """
        if not logs:
            return self._empty_response()

        self.logs = logs
        self.valid_logs = [log for log in logs if self.validate_log_entry(log)]

        if not self.valid_logs:
            return self._empty_response()

        # Process logs
        endpoint_stats = self._calculate_endpoint_stats()
        performance_issues = self._detect_performance_issues(endpoint_stats)
        recommendations = self._generate_recommendations(endpoint_stats, performance_issues)
        hourly_distribution = self._calculate_hourly_distribution()
        top_users = self._get_top_users_by_requests()

        # Calculate summary statistics
        total_requests = len(self.valid_logs)
        timestamps = [self.parse_timestamp(log['timestamp']) for log in self.valid_logs]
        time_range = {
            "start": min(timestamps).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "end": max(timestamps).strftime("%Y-%m-%dT%H:%M:%SZ")
        }
        avg_response_time = statistics.mean([log['response_time_ms'] for log in self.valid_logs])

        # Calculate error rate
        error_count = sum(1 for log in self.valid_logs if log['status_code'] >= 400)
        error_rate = (error_count / total_requests) * 100 if total_requests > 0 else 0

        # Advanced features
        cost_analysis = self._calculate_cost_analysis()
        rate_limit_violations = self._analyze_rate_limits()

        return {
            "summary": {
                "total_requests": total_requests,
                "time_range": time_range,
                "avg_response_time_ms": round(avg_response_time, 2),
                "error_rate_percentage": round(error_rate, 2)
            },
            "endpoint_stats": endpoint_stats,
            "performance_issues": performance_issues,
            "recommendations": recommendations,
            "hourly_distribution": hourly_distribution,
            "top_users_by_requests": top_users,
            "cost_analysis": cost_analysis,
            "rate_limit_violations": rate_limit_violations
        }

    def _empty_response(self) -> Dict[str, Any]:
        """Return empty response structure for invalid input."""
        return {
            "summary": {
                "total_requests": 0,
                "time_range": {"start":"", "end":""},
                "avg_response_time_ms": 0,
                "error_rate_percentage": 0
            },
            "endpoint_stats": [],
            "performance_issues": [],
            "recommendations": [],
            "hourly_distribution": {},
            "top_users_by_requests": [],
            "cost_analysis": {},
            "rate_limit_violations": {}
        }


    def _calculate_endpoint_stats(self) -> List[Dict[str, Any]]:
        """Calculate statistics for each endpoint."""
        endpoint_data = defaultdict(list)

        for log in self.valid_logs:
            endpoint_data[log['endpoint']].append(log)

        endpoint_stats = []

        for endpoint, logs in endpoint_data.items():
            response_times = [log['response_time_ms'] for log in logs]
            status_codes = [log['status_code'] for log in logs]

            request_count = len(logs)
            avg_response_time = statistics.mean(response_times) if response_times else 0
            slowest_request = max(response_times) if response_times else 0
            fastest_request = min(response_times) if response_times else 0
            error_count = sum(1 for code in status_codes if code >= 400)
            most_common_status = Counter(status_codes).most_common(1)[0][0] if status_codes else 0

            endpoint_stats.append({
                "endpoint": endpoint,
                "request_count": request_count,
                "avg_response_time_ms": round(avg_response_time, 2),
                "slowest_request_ms": slowest_request,
                "fastest_request_ms": fastest_request,
                "error_count": error_count,
                "most_common_status": most_common_status
            })

        return endpoint_stats

    def _detect_performance_issues(self, endpoint_stats: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect performance issues based on thresholds."""
        issues = []

        for stats in endpoint_stats:
            endpoint = stats['endpoint']
            avg_response_time = stats['avg_response_time_ms']
            error_rate = (stats['error_count'] / stats['request_count']) * 100

            # Check for slow endpoints
            if avg_response_time > PERFORMANCE_THRESHOLDS['critical']:
                issues.append({
                    "type": "slow_endpoint",
                    "endpoint": endpoint,
                    "avg_response_time_ms": avg_response_time,
                    "threshold_ms": PERFORMANCE_THRESHOLDS['critical'],
                    "severity": "critical"
                })
            elif avg_response_time > PERFORMANCE_THRESHOLDS['high']:
                issues.append({
                    "type": "slow_endpoint",
                    "endpoint": endpoint,
                    "avg_response_time_ms": avg_response_time,
                    "threshold_ms": PERFORMANCE_THRESHOLDS['high'],
                    "severity": "high"
                })
            elif avg_response_time > PERFORMANCE_THRESHOLDS['medium']:
                issues.append({
                    "type": "slow_endpoint",
                    "endpoint": endpoint,
                    "avg_response_time_ms": avg_response_time,
                    "threshold_ms": PERFORMANCE_THRESHOLDS['medium'],
                    "severity": "medium"
                })

            # Check for high error rates
            if error_rate > ERROR_RATE_THRESHOLDS['critical']:
                issues.append({
                    "type": "high_error_rate",
                    "endpoint": endpoint,
                    "error_rate_percentage": round(error_rate, 2),
                    "severity": "critical"
                })
            elif error_rate > ERROR_RATE_THRESHOLDS['high']:
                issues.append({
                    "type": "high_error_rate",
                    "endpoint": endpoint,
                    "error_rate_percentage": round(error_rate, 2),
                    "severity": "high"
                })
            elif error_rate > ERROR_RATE_THRESHOLDS['medium']:
                issues.append({
                    "type": "high_error_rate",
                    "endpoint": endpoint,
                    "error_rate_percentage": round(error_rate, 2),
                    "severity": "medium"
                })

        return issues

    def _generate_recommendations(self, endpoint_stats: List[Dict[str, Any]],
                                  performance_issues: List[Dict[str, Any]]) -> List[str]:
        """Generate actionable recommendations based on analytics."""
        recommendations = []

        for stats in endpoint_stats:
            endpoint = stats['endpoint']
            request_count = stats['request_count']
            avg_response_time = stats['avg_response_time_ms']
            error_rate = (stats['error_count'] / stats['request_count']) * 100

            # Caching recommendations for high-frequency GET endpoints
            if (request_count > 100 and
                    any(issue['type'] == 'slow_endpoint' for issue in performance_issues
                        if issue['endpoint'] == endpoint and issue['severity'] in ['medium', 'high', 'critical'])):
                recommendations.append(
                    f"Consider caching for {endpoint} ({request_count} requests, "
                    f"avg response time {avg_response_time}ms)"
                )

            # Performance investigation recommendations
            if avg_response_time > PERFORMANCE_THRESHOLDS['medium']:
                recommendations.append(
                    f"Investigate {endpoint} performance (avg {avg_response_time}ms "
                    f"exceeds {PERFORMANCE_THRESHOLDS['medium']}ms threshold)"
                )

            # Error rate alerts
            if error_rate > ERROR_RATE_THRESHOLDS['medium']:
                recommendations.append(
                    f"Alert: {endpoint} has {error_rate:.1f}% error rate"
                )

        return recommendations

    def _calculate_hourly_distribution(self) -> Dict[str, int]:
        """Calculate hourly distribution of requests."""
        hourly_counts = defaultdict(int)

        for log in self.valid_logs:
            timestamp = self.parse_timestamp(log['timestamp'])
            hour_key = timestamp.strftime("%H:00")
            hourly_counts[hour_key] += 1

        return dict(hourly_counts)

    def _get_top_users_by_requests(self, top_n: int = 5) -> List[Dict[str, Any]]:
        """Get top N users by request count."""
        user_counts = Counter(log['user_id'] for log in self.valid_logs)
        top_users = user_counts.most_common(top_n)

        return [
            {"user_id": user_id, "request_count": count}
            for user_id, count in top_users
        ]

    def _calculate_cost_analysis(self) -> Dict[str, Any]:
        """Calculate cost estimation for API calls (Option A)."""
        total_request_cost = 0
        total_execution_cost = 0
        total_memory_cost = 0

        cost_by_endpoint = defaultdict(lambda: {
            'request_cost': 0,
            'execution_cost': 0,
            'memory_cost': 0,
            'request_count': 0
        })

        for log in self.valid_logs:
            endpoint = log['endpoint']
            response_time = log['response_time_ms']
            response_size = log['response_size_bytes']

            # Request cost
            request_cost = COST_CONFIG['cost_per_request']
            total_request_cost += request_cost
            cost_by_endpoint[endpoint]['request_cost'] += request_cost

            # Execution cost
            execution_cost = response_time * COST_CONFIG['cost_per_millisecond']
            total_execution_cost += execution_cost
            cost_by_endpoint[endpoint]['execution_cost'] += execution_cost

            # Memory cost
            if response_size <= 1024:  # 0-1KB
                memory_cost = COST_CONFIG['memory_costs']['0-1KB']
            elif response_size <= 10240:  # 1-10KB
                memory_cost = COST_CONFIG['memory_costs']['1-10KB']
            else:  # 10KB+
                memory_cost = COST_CONFIG['memory_costs']['10KB+']

            total_memory_cost += memory_cost
            cost_by_endpoint[endpoint]['memory_cost'] += memory_cost
            cost_by_endpoint[endpoint]['request_count'] += 1

        # Format cost by endpoint
        endpoint_costs = []
        for endpoint, costs in cost_by_endpoint.items():
            total_endpoint_cost = (costs['request_cost'] +
                                   costs['execution_cost'] +
                                   costs['memory_cost'])
            cost_per_request = (total_endpoint_cost / costs['request_count']
                                if costs['request_count'] > 0 else 0)

            endpoint_costs.append({
                "endpoint": endpoint,
                "total_cost": round(total_endpoint_cost, 4),
                "cost_per_request": round(cost_per_request, 6)
            })

        total_cost = total_request_cost + total_execution_cost + total_memory_cost

        # Simple optimization potential (could be enhanced)
        optimization_potential = total_cost * 0.1  # Assume 10% optimization potential

        return {
            "total_cost_usd": round(total_cost, 4),
            "cost_breakdown": {
                "request_costs": round(total_request_cost, 4),
                "execution_costs": round(total_execution_cost, 4),
                "memory_costs": round(total_memory_cost, 4)
            },
            "cost_by_endpoint": endpoint_costs,
            "optimization_potential_usd": round(optimization_potential, 4)
        }

    def _analyze_rate_limits(self) -> Dict[str, Any]:
        """Analyze rate limit violations (Option C)."""
        user_violations = []
        endpoint_violations = []

        # Group logs by user and minute/hour
        user_minute_counts = defaultdict(lambda: defaultdict(int))
        user_hour_counts = defaultdict(lambda: defaultdict(int))
        endpoint_minute_counts = defaultdict(lambda: defaultdict(int))
        endpoint_hour_counts = defaultdict(lambda: defaultdict(int))

        for log in self.valid_logs:
            timestamp = self.parse_timestamp(log['timestamp'])
            user_id = log['user_id']
            endpoint = log['endpoint']

            # Minute key (YYYY-MM-DD HH:MM)
            minute_key = timestamp.strftime("%Y-%m-%d %H:%M")
            # Hour key (YYYY-MM-DD HH)
            hour_key = timestamp.strftime("%Y-%m-%d %H")

            user_minute_counts[user_id][minute_key] += 1
            user_hour_counts[user_id][hour_key] += 1
            endpoint_minute_counts[endpoint][minute_key] += 1
            endpoint_hour_counts[endpoint][hour_key] += 1

        # Check user violations
        for user_id, minute_counts in user_minute_counts.items():
            for minute, count in minute_counts.items():
                if count > RATE_LIMIT_CONFIG['rate_limits']['per_user']['requests_per_minute']:
                    user_violations.append({
                        "user_id": user_id,
                        "violation_type": "per_minute",
                        "limit": RATE_LIMIT_CONFIG['rate_limits']['per_user']['requests_per_minute'],
                        "actual": count,
                        "timestamp": minute + ":00Z"
                    })

        for user_id, hour_counts in user_hour_counts.items():
            for hour, count in hour_counts.items():
                if count > RATE_LIMIT_CONFIG['rate_limits']['per_user']['requests_per_hour']:
                    user_violations.append({
                        "user_id": user_id,
                        "violation_type": "per_hour",
                        "limit": RATE_LIMIT_CONFIG['rate_limits']['per_user']['requests_per_hour'],
                        "actual": count,
                        "timestamp": hour + ":00:00Z"
                    })

        # Check endpoint violations
        for endpoint, minute_counts in endpoint_minute_counts.items():
            for minute, count in minute_counts.items():
                if count > RATE_LIMIT_CONFIG['rate_limits']['per_endpoint']['requests_per_minute']:
                    endpoint_violations.append({
                        "endpoint": endpoint,
                        "violation_type": "per_minute",
                        "limit": RATE_LIMIT_CONFIG['rate_limits']['per_endpoint']['requests_per_minute'],
                        "actual": count,
                        "timestamp": minute + ":00Z"
                    })

        for endpoint, hour_counts in endpoint_hour_counts.items():
            for hour, count in hour_counts.items():
                if count > RATE_LIMIT_CONFIG['rate_limits']['per_endpoint']['requests_per_hour']:
                    endpoint_violations.append({
                        "endpoint": endpoint,
                        "violation_type": "per_hour",
                        "limit": RATE_LIMIT_CONFIG['rate_limits']['per_endpoint']['requests_per_hour'],
                        "actual": count
                    })

        return {
            "user_violations": user_violations,
            "endpoint_violations": endpoint_violations,
            "total_violations": len(user_violations) + len(endpoint_violations)
        }


# Main function for external use
def analyze_api_logs(logs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze API logs and generate comprehensive analytics.

    Args:
        logs: List of API log entries

    Returns:
        Dictionary containing comprehensive analytics including:
        - Summary statistics
        - Endpoint-specific statistics
        - Performance issues
        - Recommendations
        - Hourly distribution
        - Top users
        - Cost analysis
        - Rate limit violations
    """
    analyzer = APILogAnalyzer()
    return analyzer.analyze_api_logs(logs)


# Example usage
if __name__ == "__main__":
    # Load sample data
    with open('tests/test_data/sample_test_data_small.json', 'r') as f:
        sample_logs = json.load(f)

    # Analyze logs
    result = analyze_api_logs(sample_logs)

    # Print results
    print(json.dumps(result, indent=2))