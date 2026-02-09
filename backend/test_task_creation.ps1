Write-Host "=== Testing FastAPI Task Creation Endpoints ==="
Write-Host ""

Write-Host "Step 1: Register a new user..."
$registerBody = @{
    email = "test@example.com"
    password = "testpassword"
} | ConvertTo-Json -Compress

try {
    $registerResult = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/auth/register" -Method Post -ContentType "application/x-www-form-urlencoded" -Body "email=test@example.com&password=testpassword"
    Write-Host "Registration successful:" -ForegroundColor Green
    $registerResult | ConvertTo-Json
} catch {
    Write-Host "Registration failed:" -ForegroundColor Red
    Write-Host $_.Exception.Message
    Write-Host "Response body:" $_.ErrorDetails.Message
}

Write-Host ""
Write-Host "----------------------------------------"
Write-Host ""

Write-Host "Step 2: Login with the registered user..."

try {
    $loginResult = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/auth/login" -Method Post -ContentType "application/x-www-form-urlencoded" -Body "email=test@example.com&password=testpassword"
    Write-Host "Login successful:" -ForegroundColor Green
    $loginResult | ConvertTo-Json

    $token = $loginResult.access_token
    Write-Host ""
    Write-Host "Extracted token: $token"
    Write-Host ""
    Write-Host "----------------------------------------"
    Write-Host ""

    if ($token) {
        Write-Host "Step 3: Create a task with the obtained token..."

        $taskBody = @{
            title = "Test task from PowerShell"
            description = "This is a test task created via PowerShell"
            completed = $false
        } | ConvertTo-Json -Compress

        try {
            $taskResult = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/tasks" -Method Post -ContentType "application/json" -Headers @{ "Authorization" = "Bearer $token" } -Body $taskBody
            Write-Host "Task creation successful:" -ForegroundColor Green
            $taskResult | ConvertTo-Json
        } catch {
            Write-Host "Task creation failed:" -ForegroundColor Red
            Write-Host "Status Code:" $_.Exception.Response.StatusCode.value__
            Write-Host "Response Body:" $_.ErrorDetails.Message

            # Try to parse the error details to see validation errors
            try {
                $errorDetails = $_.ErrorDetails.Message | ConvertFrom-Json
                Write-Host "Detailed Error Info:" -ForegroundColor Yellow
                $errorDetails | ConvertTo-Json -Depth 5
            } catch {
                Write-Host "Could not parse error details as JSON"
            }
        }
    } else {
        Write-Host "Failed to extract token from login response" -ForegroundColor Red
    }
} catch {
    Write-Host "Login failed:" -ForegroundColor Red
    Write-Host "Status Code:" $_.Exception.Response.StatusCode.value__
    Write-Host "Response Body:" $_.ErrorDetails.Message
}