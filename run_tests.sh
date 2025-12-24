#!/bin/bash

echo "Running all tests with coverage using unittest..."
echo "=================================="

# Check if running inside Docker or locally
if command -v python3 &> /dev/null; then
    PYTHON=python3
else
    PYTHON=python
fi

# Install test dependencies if not present
$PYTHON -m pip install coverage prisma pandas numpy httpx fastapi pydantic python-dotenv --quiet 2>/dev/null

# Generate Prisma client first
echo "Generating Prisma client..."
$PYTHON -m prisma generate

# Run tests with coverage using unittest
$PYTHON -m coverage run -m unittest discover -s tests -p "test_*.py" -v

# Check if tests passed
if [ $? -eq 0 ]; then
    echo ""
    echo "=================================="
    echo "All tests passed!"
    echo "=================================="
    echo ""
    
    # Generate coverage reports
    $PYTHON -m coverage report
    $PYTHON -m coverage html
    $PYTHON -m coverage xml
    
    echo ""
    echo "Coverage reports generated:"
    echo "  - HTML: htmlcov/index.html"
    echo "  - XML: coverage.xml"
    echo ""
    echo "To view HTML coverage report:"
    echo "  open htmlcov/index.html"
else
    echo ""
    echo "=================================="
    echo "Some tests failed!"
    echo "=================================="
    exit 1
fi
