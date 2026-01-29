#!/bin/bash

# AI Observability Platform - Quick Start Script

echo "🤖 Starting AI Observability Platform..."
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    uv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
uv pip install -e .

# Start the backend server in background
echo "Starting backend server on port 3000..."
python -m template_mcp_server.src.main &
SERVER_PID=$!

# Wait for server to start
echo "Waiting for server to initialize..."
sleep 5

# Check if dashboard dependencies are installed
if [ ! -d "dashboard/node_modules" ]; then
    echo "Installing dashboard dependencies..."
    cd dashboard
    npm install
    cd ..
fi

# Start the dashboard
echo "Starting dashboard on port 3001..."
cd dashboard
npm run dev &
DASHBOARD_PID=$!
cd ..

echo ""
echo "✅ Platform is starting!"
echo ""
echo "📊 Dashboard: http://localhost:3001"
echo "🔌 API: http://localhost:3000/observability"
echo "📖 API Docs: http://localhost:3000/docs"
echo ""
echo "To generate test data, run:"
echo "  python examples/generate_test_data.py"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for Ctrl+C
trap "echo ''; echo 'Stopping services...'; kill $SERVER_PID $DASHBOARD_PID; exit" INT
wait
