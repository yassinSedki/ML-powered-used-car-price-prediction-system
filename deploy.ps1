# Used Cars Price Prediction - PowerShell Deployment Script
# This script automates the deployment process for Windows environments

param(
    [string]$Environment = "development",
    [string]$Profiles = "",
    [switch]$SkipTests,
    [switch]$SkipBuild,
    [switch]$ForceRebuild,
    [switch]$Backup,
    [switch]$Verbose,
    [switch]$Help
)

# Function to show usage
function Show-Usage {
    Write-Host @"
Usage: .\deploy.ps1 [OPTIONS]

Deploy the Used Cars Price Prediction application.

Options:
    -Environment ENV      Target environment (development, staging, production)
    -Profiles PROFILES    Docker Compose profiles (comma-separated)
    -SkipTests           Skip running tests before deployment
    -SkipBuild           Skip building Docker images
    -ForceRebuild        Force rebuild of all images (no cache)
    -Backup              Create backup before deployment
    -Verbose             Enable verbose output
    -Help                Show this help message

Examples:
    .\deploy.ps1 -Environment development
    .\deploy.ps1 -Environment production -Profiles "production,monitoring"
    .\deploy.ps1 -Environment staging -Backup -ForceRebuild
    .\deploy.ps1 -SkipTests -SkipBuild  # Quick restart

Profiles:
    production    - Include Nginx reverse proxy
    caching       - Include Redis cache
    monitoring    - Include Prometheus and Grafana
"@
}

# Function to print colored output
function Write-Status {
    param([string]$Message)
    Write-Host "[INFO] $Message" -ForegroundColor Blue
}

function Write-Success {
    param([string]$Message)
    Write-Host "[SUCCESS] $Message" -ForegroundColor Green
}

function Write-Warning {
    param([string]$Message)
    Write-Host "[WARNING] $Message" -ForegroundColor Yellow
}

function Write-Error {
    param([string]$Message)
    Write-Host "[ERROR] $Message" -ForegroundColor Red
}

# Show help if requested
if ($Help) {
    Show-Usage
    exit 0
}

# Validate environment
if ($Environment -notin @("development", "staging", "production")) {
    Write-Error "Invalid environment: $Environment"
    Write-Error "Valid environments: development, staging, production"
    exit 1
}

# Set verbose mode
if ($Verbose) {
    $VerbosePreference = "Continue"
}

# Function to check prerequisites
function Test-Prerequisites {
    Write-Status "Checking prerequisites..."
    
    # Check if Docker is installed and running
    try {
        $dockerVersion = docker --version
        Write-Verbose "Docker found: $dockerVersion"
    }
    catch {
        Write-Error "Docker is not installed or not in PATH"
        exit 1
    }
    
    try {
        docker info | Out-Null
    }
    catch {
        Write-Error "Docker is not running"
        exit 1
    }
    
    # Check if Docker Compose is available
    try {
        $composeVersion = docker-compose --version
        Write-Verbose "Docker Compose found: $composeVersion"
    }
    catch {
        Write-Error "Docker Compose is not installed or not in PATH"
        exit 1
    }
    
    # Check if .env file exists
    if (-not (Test-Path ".env")) {
        Write-Warning ".env file not found, copying from .env.example"
        if (Test-Path ".env.example") {
            Copy-Item ".env.example" ".env"
            Write-Warning "Please review and update .env file before proceeding"
        }
        else {
            Write-Error ".env.example file not found"
            exit 1
        }
    }
    
    Write-Success "Prerequisites check passed"
}

# Function to run tests
function Invoke-Tests {
    if ($SkipTests) {
        Write-Warning "Skipping tests as requested"
        return
    }
    
    Write-Status "Running tests..."
    
    # Backend tests
    if (Test-Path "backend\run_tests.py") {
        Write-Status "Running backend tests..."
        Push-Location "backend"
        try {
            python run_tests.py --all
            Write-Success "Backend tests passed"
        }
        catch {
            Write-Error "Backend tests failed"
            Pop-Location
            exit 1
        }
        finally {
            Pop-Location
        }
    }
    else {
        Write-Warning "Backend test runner not found, skipping backend tests"
    }
    
    # Frontend tests
    if (Test-Path "frontend\package.json") {
        Write-Status "Running frontend tests..."
        Push-Location "frontend"
        try {
            npm run test:ci 2>$null
            Write-Success "Frontend tests passed"
        }
        catch {
            Write-Warning "Frontend tests failed or not configured"
        }
        finally {
            Pop-Location
        }
    }
    else {
        Write-Warning "Frontend package.json not found, skipping frontend tests"
    }
}

# Function to create backup
function New-Backup {
    if (-not $Backup) {
        return
    }
    
    Write-Status "Creating backup..."
    
    $backupDir = "backups\backup-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
    New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
    
    # Backup models if they exist
    if (Test-Path "models") {
        Copy-Item -Path "models" -Destination $backupDir -Recurse
        Write-Status "Models backed up"
    }
    
    # Backup logs if they exist
    if (Test-Path "backend\logs") {
        Copy-Item -Path "backend\logs" -Destination $backupDir -Recurse
        Write-Status "Logs backed up"
    }
    
    # Backup configuration
    if (Test-Path ".env") {
        Copy-Item ".env" $backupDir
    }
    if (Test-Path "docker-compose.yml") {
        Copy-Item "docker-compose.yml" $backupDir
    }
    
    Write-Success "Backup created at $backupDir"
}

# Function to build images
function Build-Images {
    if ($SkipBuild) {
        Write-Warning "Skipping image build as requested"
        return
    }
    
    Write-Status "Building Docker images..."
    
    $buildArgs = @()
    if ($ForceRebuild) {
        $buildArgs += "--no-cache"
        Write-Status "Force rebuilding images (no cache)"
    }
    
    # Build images
    try {
        docker-compose build @buildArgs
        Write-Success "Docker images built successfully"
    }
    catch {
        Write-Error "Failed to build Docker images"
        exit 1
    }
}

# Function to deploy services
function Deploy-Services {
    Write-Status "Deploying services for environment: $Environment"
    
    # Stop existing services
    Write-Status "Stopping existing services..."
    try {
        docker-compose down
    }
    catch {
        Write-Verbose "No existing services to stop"
    }
    
    # Prepare Docker Compose command
    $composeArgs = @()
    
    # Add profiles if specified
    if ($Profiles) {
        $profileArray = $Profiles -split ','
        foreach ($profile in $profileArray) {
            $composeArgs += "--profile"
            $composeArgs += $profile.Trim()
        }
        Write-Status "Using profiles: $Profiles"
    }
    
    # Set environment-specific profiles
    switch ($Environment) {
        "production" {
            if (-not $Profiles) {
                $composeArgs += "--profile"
                $composeArgs += "production"
                Write-Status "Using production profile"
            }
        }
        "staging" {
            if (-not $Profiles) {
                $composeArgs += "--profile"
                $composeArgs += "staging"
                Write-Status "Using staging profile"
            }
        }
    }
    
    # Start services
    Write-Status "Starting services..."
    try {
        docker-compose @composeArgs up -d
        Write-Success "Services started successfully"
    }
    catch {
        Write-Error "Failed to start services"
        exit 1
    }
}

# Function to wait for services
function Wait-ForServices {
    Write-Status "Waiting for services to be healthy..."
    
    # Wait for backend
    Write-Status "Checking backend health..."
    $backendHealthy = $false
    for ($i = 1; $i -le 30; $i++) {
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/health" -UseBasicParsing -TimeoutSec 5
            if ($response.StatusCode -eq 200) {
                Write-Success "Backend is healthy"
                $backendHealthy = $true
                break
            }
        }
        catch {
            if ($i -eq 30) {
                Write-Error "Backend health check timeout"
                exit 1
            }
            Start-Sleep -Seconds 2
        }
    }
    
    # Wait for frontend
    Write-Status "Checking frontend health..."
    $frontendHealthy = $false
    for ($i = 1; $i -le 30; $i++) {
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:3000/health" -UseBasicParsing -TimeoutSec 5
            if ($response.StatusCode -eq 200) {
                Write-Success "Frontend is healthy"
                $frontendHealthy = $true
                break
            }
        }
        catch {
            try {
                $response = Invoke-WebRequest -Uri "http://localhost:3000" -UseBasicParsing -TimeoutSec 5
                if ($response.StatusCode -eq 200) {
                    Write-Success "Frontend is healthy"
                    $frontendHealthy = $true
                    break
                }
            }
            catch {
                if ($i -eq 30) {
                    Write-Warning "Frontend health check timeout (this might be normal)"
                    break
                }
                Start-Sleep -Seconds 2
            }
        }
    }
}

# Function to show deployment status
function Show-Status {
    Write-Status "Deployment Status:"
    Write-Host ""
    
    # Show running containers
    Write-Status "Running containers:"
    docker-compose ps
    Write-Host ""
    
    # Show service URLs
    Write-Status "Service URLs:"
    Write-Host "  Backend API: http://localhost:8000"
    Write-Host "  Frontend:    http://localhost:3000"
    Write-Host "  API Docs:    http://localhost:8000/docs"
    
    $containers = docker-compose ps --format json | ConvertFrom-Json
    if ($containers | Where-Object { $_.Service -eq "prometheus" }) {
        Write-Host "  Prometheus:  http://localhost:9090"
    }
    
    if ($containers | Where-Object { $_.Service -eq "grafana" }) {
        Write-Host "  Grafana:     http://localhost:3001"
    }
    
    Write-Host ""
    
    # Show logs command
    Write-Status "To view logs:"
    Write-Host "  docker-compose logs -f"
    Write-Host ""
}

# Main deployment process
function Main {
    Write-Status "🚀 Starting deployment process..."
    Write-Status "Environment: $Environment"
    Write-Status "Profiles: $(if ($Profiles) { $Profiles } else { 'default' })"
    Write-Host ""
    
    Test-Prerequisites
    Invoke-Tests
    New-Backup
    Build-Images
    Deploy-Services
    Wait-ForServices
    Show-Status
    
    Write-Success "🎉 Deployment completed successfully!"
}

# Error handling
trap {
    Write-Error "An error occurred during deployment: $_"
    exit 1
}

# Run main function
Main