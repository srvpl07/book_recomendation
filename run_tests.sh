#!/bin/bash

# LuminaLib Test Runner
# This script creates a virtual environment and runs the test suite

set -e

echo "🧪 LuminaLib Test Runner"
echo "========================"
echo ""

# Change to script directory
cd "$(dirname "$0")"

# Use Python (pyenv managed)
PYTHON_CMD="python"

# Create virtual environment if it doesn't exist
if [ ! -d "venv_tests" ]; then
    echo "📦 Creating virtual environment with $(python --version)..."
    $PYTHON_CMD -m venv venv_tests
else
    echo "📦 Using existing virtual environment..."
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv_tests/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --quiet --upgrade pip
pip install --quiet -r requirements-test.txt

# Run tests
echo ""
echo "🚀 Running tests..."
echo "===================="
echo ""

# Run pytest with coverage
python -m pytest tests/ -v --tb=short

# Check exit code
TEST_EXIT_CODE=$?

# Deactivate virtual environment
deactivate

echo ""
if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo "✅ All tests passed!"
else
    echo "❌ Some tests failed. Exit code: $TEST_EXIT_CODE"
fi

exit $TEST_EXIT_CODE
