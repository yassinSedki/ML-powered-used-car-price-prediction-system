#!/bin/bash

# Used Cars Price Prediction - Deployment Script
# This script automates the deployment process for different environments

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default values
ENVIRONMENT="development"
PROFILES=""
SKIP_TESTS=false
SKIP_BUILD=false
FORCE_REBUILD=false
BACKUP_BEFORE_DEPLOY=false
VERBOSE=false

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to show usage
show_usage() {
    cat << EOF
Usage: $0 [OPTIONS]

Deploy the Used Cars Price Prediction application.

Options:
    -e, --environment ENV     Target environment (development, staging, production)
    -p, --profiles PROFILES   Docker Compose profiles (comma-separated)
    -t, --skip-tests         Skip running tests before deployment
    -b, --skip-build         Skip building Docker images
    -f, --force-rebuild      Force rebuild of all images (no cache)
    -B, --backup             Create backup before deployment
    -v, --verbose            Enable verbose output
    -h, --help               Show this help message

Examples:
    $0 --environment development
    $0 --environment production --profiles production,monitoring
    $0 --environment staging --backup --force-rebuild
    $0 --skip-tests --skip-build  # Quick restart

Profiles:
    production    - Include Nginx reverse proxy
    caching       - Include Redis cache
    monitoring    - Include Prometheus and Grafana

EOF
}

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -e|--environment)
            ENVIRONMENT="$2"
            shift 2
            ;;
        -p|--profiles)
            PROFILES="$2"
            shift 2
            ;;
        -t|--skip-tests)
            SKIP_TESTS=true
            shift
            ;;
        -b|--skip-build)
            SKIP_BUILD=true
            shift
            ;;
        -f|--force-rebuild)
            FORCE_REBUILD=true
            shift
            ;;
        -B|--backup)
            BACKUP_BEFORE_DEPLOY=true
            shift
            ;;
        -v|--verbose)
            VERBOSE=true
            shift
            ;;
        -h|--help)
            show_usage
            exit 0
            ;;
        *)
            print_error "Unknown option: $1"
            show_usage
            exit 1
            ;;
    esac
done

# Validate environment
if [[ ! "$ENVIRONMENT" =~ ^(development|staging|production)$ ]]; then
    print_error "Invalid environment: $ENVIRONMENT"
    print_error "Valid environments: development, staging, production"
    exit 1
fi

# Set verbose mode
if [[ "$VERBOSE" == "true" ]]; then
    set -x
fi

# Function to check prerequisites
check_prerequisites() {
    print_status "Checking prerequisites..."
    
    # Check if Docker is installed and running
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed or not in PATH"
        exit 1
    fi
    
    if ! docker info &> /dev/null; then
        print_error "Docker is not running"
        exit 1
    fi
    
    # Check if Docker Compose is available
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed or not in PATH"
        exit 1
    fi
    
    # Check if .env file exists
    if [[ ! -f ".env" ]]; then
        print_warning ".env file not found, copying from .env.example"
        if [[ -f ".env.example" ]]; then
            cp .env.example .env
            print_warning "Please review and update .env file before proceeding"
        else
            print_error ".env.example file not found"
            exit 1
        fi
    fi
    
    print_success "Prerequisites check passed"
}

# Function to run tests
run_tests() {
    if [[ "$SKIP_TESTS" == "true" ]]; then
        print_warning "Skipping tests as requested"
        return 0
    fi
    
    print_status "Running tests..."
    
    # Backend tests
    if [[ -f "backend/run_tests.py" ]]; then
        print_status "Running backend tests..."
        cd backend
        python run_tests.py --all || {
            print_error "Backend tests failed"
            cd ..
            exit 1
        }
        cd ..
        print_success "Backend tests passed"
    else
        print_warning "Backend test runner not found, skipping backend tests"
    fi
    
    # Frontend tests
    if [[ -f "frontend/package.json" ]]; then
        print_status "Running frontend tests..."
        cd frontend
        if npm run test:ci &> /dev/null; then
            print_success "Frontend tests passed"
        else
            print_warning "Frontend tests failed or not configured"
        fi
        cd ..
    else
        print_warning "Frontend package.json not found, skipping frontend tests"
    fi
}

# Function to create backup
create_backup() {
    if [[ "$BACKUP_BEFORE_DEPLOY" == "false" ]]; then
        return 0
    fi
    
    print_status "Creating backup..."
    
    BACKUP_DIR="backups/backup-$(date +%Y%m%d-%H%M%S)"
    mkdir -p "$BACKUP_DIR"
    
    # Backup models if they exist
    if [[ -d "models" ]]; then
        cp -r models "$BACKUP_DIR/"
        print_status "Models backed up"
    fi
    
    # Backup logs if they exist
    if [[ -d "backend/logs" ]]; then
        cp -r backend/logs "$BACKUP_DIR/"
        print_status "Logs backed up"
    fi
    
    # Backup configuration
    cp .env "$BACKUP_DIR/" 2>/dev/null || true
    cp docker-compose.yml "$BACKUP_DIR/" 2>/dev/null || true
    
    print_success "Backup created at $BACKUP_DIR"
}

# Function to build images
build_images() {
    if [[ "$SKIP_BUILD" == "true" ]]; then
        print_warning "Skipping image build as requested"
        return 0
    fi
    
    print_status "Building Docker images..."
    
    BUILD_ARGS=""
    if [[ "$FORCE_REBUILD" == "true" ]]; then
        BUILD_ARGS="--no-cache"
        print_status "Force rebuilding images (no cache)"
    fi
    
    # Build images
    docker-compose build $BUILD_ARGS || {
        print_error "Failed to build Docker images"
        exit 1
    }
    
    print_success "Docker images built successfully"
}

# Function to deploy services
deploy_services() {
    print_status "Deploying services for environment: $ENVIRONMENT"
    
    # Stop existing services
    print_status "Stopping existing services..."
    docker-compose down || true
    
    # Prepare Docker Compose command
    COMPOSE_CMD="docker-compose"
    
    # Add profiles if specified
    if [[ -n "$PROFILES" ]]; then
        IFS=',' read -ra PROFILE_ARRAY <<< "$PROFILES"
        for profile in "${PROFILE_ARRAY[@]}"; do
            COMPOSE_CMD="$COMPOSE_CMD --profile $profile"
        done
        print_status "Using profiles: $PROFILES"
    fi
    
    # Set environment-specific profiles
    case $ENVIRONMENT in
        production)
            if [[ -z "$PROFILES" ]]; then
                COMPOSE_CMD="$COMPOSE_CMD --profile production"
                print_status "Using production profile"
            fi
            ;;
        staging)
            if [[ -z "$PROFILES" ]]; then
                COMPOSE_CMD="$COMPOSE_CMD --profile staging"
                print_status "Using staging profile"
            fi
            ;;
    esac
    
    # Start services
    print_status "Starting services..."
    $COMPOSE_CMD up -d || {
        print_error "Failed to start services"
        exit 1
    }
    
    print_success "Services started successfully"
}

# Function to wait for services
wait_for_services() {
    print_status "Waiting for services to be healthy..."
    
    # Wait for backend
    print_status "Checking backend health..."
    for i in {1..30}; do
        if curl -f http://localhost:8000/api/v1/health &> /dev/null; then
            print_success "Backend is healthy"
            break
        fi
        if [[ $i -eq 30 ]]; then
            print_error "Backend health check timeout"
            exit 1
        fi
        sleep 2
    done
    
    # Wait for frontend
    print_status "Checking frontend health..."
    for i in {1..30}; do
        if curl -f http://localhost:3000/health &> /dev/null || curl -f http://localhost:3000 &> /dev/null; then
            print_success "Frontend is healthy"
            break
        fi
        if [[ $i -eq 30 ]]; then
            print_warning "Frontend health check timeout (this might be normal)"
            break
        fi
        sleep 2
    done
}

# Function to show deployment status
show_status() {
    print_status "Deployment Status:"
    echo
    
    # Show running containers
    print_status "Running containers:"
    docker-compose ps
    echo
    
    # Show service URLs
    print_status "Service URLs:"
    echo "  Backend API: http://localhost:8000"
    echo "  Frontend:    http://localhost:3000"
    echo "  API Docs:    http://localhost:8000/docs"
    
    if docker-compose ps | grep -q prometheus; then
        echo "  Prometheus:  http://localhost:9090"
    fi
    
    if docker-compose ps | grep -q grafana; then
        echo "  Grafana:     http://localhost:3001"
    fi
    
    echo
    
    # Show logs command
    print_status "To view logs:"
    echo "  docker-compose logs -f"
    echo
}

# Function to cleanup on exit
cleanup() {
    if [[ "$VERBOSE" == "true" ]]; then
        set +x
    fi
}

# Set trap for cleanup
trap cleanup EXIT

# Main deployment process
main() {
    print_status "🚀 Starting deployment process..."
    print_status "Environment: $ENVIRONMENT"
    print_status "Profiles: ${PROFILES:-default}"
    echo
    
    check_prerequisites
    run_tests
    create_backup
    build_images
    deploy_services
    wait_for_services
    show_status
    
    print_success "🎉 Deployment completed successfully!"
}

# Run main function
main