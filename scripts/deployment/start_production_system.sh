#!/bin/bash

# PBPK System Production Startup Script
# This script starts the complete PBPK system in production mode

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Configuration
BACKEND_PORT=8091
FRONTEND_PORT=3000
REDIS_PORT=6379

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${PURPLE}$1${NC}"
}

print_step() {
    echo -e "${CYAN}[STEP]${NC} $1"
}

# Function to check if a port is in use
check_port() {
    local port=$1
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        return 0  # Port is in use
    else
        return 1  # Port is free
    fi
}

# Function to wait for service to be ready
wait_for_service() {
    local url=$1
    local service_name=$2
    local max_attempts=30
    local attempt=1
    
    print_status "Waiting for $service_name to be ready..."
    
    while [ $attempt -le $max_attempts ]; do
        if curl -s -f "$url" >/dev/null 2>&1; then
            print_status "$service_name is ready!"
            return 0
        fi
        
        echo -n "."
        sleep 2
        attempt=$((attempt + 1))
    done
    
    print_error "$service_name failed to start within expected time"
    return 1
}

# Function to start Redis
start_redis() {
    print_step "Starting Redis server..."
    
    if check_port $REDIS_PORT; then
        print_warning "Redis is already running on port $REDIS_PORT"
    else
        # Try to start Redis
        if command -v redis-server >/dev/null 2>&1; then
            redis-server --daemonize yes --port $REDIS_PORT
            print_status "Redis started on port $REDIS_PORT"
        else
            print_warning "Redis not found. Starting without Redis (caching will be memory-only)"
        fi
    fi
}

# Function to start backend
start_backend() {
    print_step "Starting PBPK Backend..."
    
    if check_port $BACKEND_PORT; then
        print_warning "Backend port $BACKEND_PORT is already in use"
        print_status "Checking if backend is already running..."
        
        if curl -s -f "http://localhost:$BACKEND_PORT/health" >/dev/null 2>&1; then
            print_status "Backend is already running and healthy"
            return 0
        else
            print_error "Port $BACKEND_PORT is in use but backend is not responding"
            exit 1
        fi
    fi
    
    # Navigate to backend directory
    cd darwin/backend/kec_unified_api
    
    # Check if virtual environment exists
    if [ ! -d "venv" ]; then
        print_status "Creating Python virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Install dependencies
    print_status "Installing Python dependencies..."
    pip install -q -r requirements.txt
    
    # Create data directory
    mkdir -p data logs
    
    # Set environment variables
    export DATABASE_URL="sqlite:///./data/pbpk.db"
    export REDIS_URL="redis://localhost:$REDIS_PORT"
    export SECRET_KEY="production-secret-key-$(date +%s)"
    export JWT_SECRET="production-jwt-secret-$(date +%s)"
    export DEBUG="false"
    export LOG_LEVEL="INFO"
    
    # Start backend server
    print_status "Starting FastAPI backend server..."
    uvicorn app.main:app --host 0.0.0.0 --port $BACKEND_PORT --workers 4 &
    BACKEND_PID=$!
    
    # Wait for backend to be ready
    if wait_for_service "http://localhost:$BACKEND_PORT/health" "Backend"; then
        print_status "Backend started successfully (PID: $BACKEND_PID)"
        echo $BACKEND_PID > ../backend.pid
    else
        print_error "Failed to start backend"
        exit 1
    fi
    
    cd - >/dev/null
}

# Function to start frontend
start_frontend() {
    print_step "Starting PBPK Frontend..."
    
    if check_port $FRONTEND_PORT; then
        print_warning "Frontend port $FRONTEND_PORT is already in use"
        print_status "Checking if frontend is already running..."
        
        if curl -s -f "http://localhost:$FRONTEND_PORT" >/dev/null 2>&1; then
            print_status "Frontend is already running"
            return 0
        else
            print_error "Port $FRONTEND_PORT is in use but frontend is not responding"
            exit 1
        fi
    fi
    
    # Navigate to frontend directory
    cd darwin/frontend/ui
    
    # Check if node_modules exists
    if [ ! -d "node_modules" ]; then
        print_status "Installing Node.js dependencies..."
        npm install
    fi
    
    # Set environment variables
    export NEXT_PUBLIC_API_URL="http://localhost:$BACKEND_PORT"
    export NEXT_PUBLIC_WS_URL="ws://localhost:$BACKEND_PORT"
    
    # Build frontend
    print_status "Building frontend application..."
    npm run build
    
    # Start frontend server
    print_status "Starting Next.js frontend server..."
    npm start &
    FRONTEND_PID=$!
    
    # Wait for frontend to be ready
    if wait_for_service "http://localhost:$FRONTEND_PORT" "Frontend"; then
        print_status "Frontend started successfully (PID: $FRONTEND_PID)"
        echo $FRONTEND_PID > ../../frontend.pid
    else
        print_error "Failed to start frontend"
        exit 1
    fi
    
    cd - >/dev/null
}

# Function to run system validation
run_validation() {
    print_step "Running system validation..."
    
    if [ -f "validate_production_system.py" ]; then
        python3 validate_production_system.py --backend-url "http://localhost:$BACKEND_PORT" --frontend-url "http://localhost:$FRONTEND_PORT"
    else
        print_warning "Validation script not found, skipping validation"
    fi
}

# Function to run demo
run_demo() {
    print_step "Running system demonstration..."
    
    if [ -f "demo_production_system.py" ]; then
        python3 demo_production_system.py --backend-url "http://localhost:$BACKEND_PORT"
    else
        print_warning "Demo script not found, skipping demo"
    fi
}

# Function to show system status
show_status() {
    print_header "PBPK SYSTEM STATUS"
    echo "===================="
    
    # Check backend
    if curl -s -f "http://localhost:$BACKEND_PORT/health" >/dev/null 2>&1; then
        print_status "Backend: ✅ Running on port $BACKEND_PORT"
    else
        print_error "Backend: ❌ Not responding on port $BACKEND_PORT"
    fi
    
    # Check frontend
    if curl -s -f "http://localhost:$FRONTEND_PORT" >/dev/null 2>&1; then
        print_status "Frontend: ✅ Running on port $FRONTEND_PORT"
    else
        print_error "Frontend: ❌ Not responding on port $FRONTEND_PORT"
    fi
    
    # Check Redis
    if redis-cli -p $REDIS_PORT ping >/dev/null 2>&1; then
        print_status "Redis: ✅ Running on port $REDIS_PORT"
    else
        print_warning "Redis: ⚠️  Not running (caching will be memory-only)"
    fi
    
    echo ""
    print_status "Access URLs:"
    echo "  Frontend: http://localhost:$FRONTEND_PORT"
    echo "  Backend API: http://localhost:$BACKEND_PORT"
    echo "  API Documentation: http://localhost:$BACKEND_PORT/docs"
    echo "  Health Check: http://localhost:$BACKEND_PORT/health"
    echo "  Performance Dashboard: http://localhost:$FRONTEND_PORT/performance"
}

# Function to stop services
stop_services() {
    print_step "Stopping PBPK System services..."
    
    # Stop backend
    if [ -f "darwin/backend/backend.pid" ]; then
        BACKEND_PID=$(cat darwin/backend/backend.pid)
        if kill -0 $BACKEND_PID 2>/dev/null; then
            kill $BACKEND_PID
            print_status "Backend stopped (PID: $BACKEND_PID)"
        fi
        rm -f darwin/backend/backend.pid
    fi
    
    # Stop frontend
    if [ -f "darwin/frontend/frontend.pid" ]; then
        FRONTEND_PID=$(cat darwin/frontend/frontend.pid)
        if kill -0 $FRONTEND_PID 2>/dev/null; then
            kill $FRONTEND_PID
            print_status "Frontend stopped (PID: $FRONTEND_PID)"
        fi
        rm -f darwin/frontend/frontend.pid
    fi
    
    # Stop Redis
    if redis-cli -p $REDIS_PORT ping >/dev/null 2>&1; then
        redis-cli -p $REDIS_PORT shutdown
        print_status "Redis stopped"
    fi
    
    print_status "All services stopped"
}

# Function to show help
show_help() {
    echo "PBPK System Production Startup Script"
    echo ""
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  start     Start all services (default)"
    echo "  stop      Stop all services"
    echo "  restart   Restart all services"
    echo "  status    Show system status"
    echo "  validate  Run system validation"
    echo "  demo      Run system demonstration"
    echo "  help      Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 start     # Start the complete system"
    echo "  $0 status    # Check system status"
    echo "  $0 validate  # Validate system functionality"
    echo "  $0 demo      # Run system demonstration"
}

# Main script logic
main() {
    print_header "🚀 PBPK SYSTEM PRODUCTION STARTUP"
    echo "======================================"
    
    case "${1:-start}" in
        "start")
            start_redis
            start_backend
            start_frontend
            echo ""
            show_status
            echo ""
            print_status "🎉 PBPK System started successfully!"
            print_status "Ready for production use!"
            ;;
        "stop")
            stop_services
            ;;
        "restart")
            stop_services
            sleep 2
            main start
            ;;
        "status")
            show_status
            ;;
        "validate")
            run_validation
            ;;
        "demo")
            run_demo
            ;;
        "help"|"-h"|"--help")
            show_help
            ;;
        *)
            print_error "Unknown command: $1"
            show_help
            exit 1
            ;;
    esac
}

# Trap to handle script interruption
trap 'print_warning "Script interrupted. Use '$0 stop' to stop services."; exit 1' INT TERM

# Run main function
main "$@"
