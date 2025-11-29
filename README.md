# Rival.io - API Log Analyzer

##  Project Overview

A high-performance serverless function for analyzing API usage patterns and generating comprehensive analytics. This solution processes API call logs to identify performance bottlenecks, cost optimization opportunities, and rate limiting violations.

**Key Features:**
-  Comprehensive API analytics and performance monitoring
-  Cost estimation and optimization recommendations  
-  Rate limiting violation detection
-  High-performance processing for large datasets
-  Robust error handling and edge case management

##  Setup Instructions

### Dependencies

This project requires **Python 3.8 or higher** and uses only the Python standard library - **no external dependencies required**.

### Installation

1. **Clone or download the project files**
```bash
   # If using git
   git clone https://github.com/appu-ui/appu-rival-assignment.git
   cd appu-rival-assignment
````
### Basic Usage
```
from function import analyze_api_logs
import json

# Load your API logs
with open('sample_test_data_small.json', 'r') as f:
    logs = json.load(f)

# Analyze the logs
result = analyze_api_logs(logs)

# Print formatted results
print(json.dumps(result, indent=2))
```
### How to Run Tests
```
# Run complete test suite
python -m unittest discover tests

# Run with verbose output
python -m unittest discover tests -v
```
## Time and Space Complexity Analysis
### Time Complexity: O(n)
Linear O(n) scaling with input size

### Space Complexity: O(n)

Linear O(n) memory usage