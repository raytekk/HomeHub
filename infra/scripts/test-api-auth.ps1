$ErrorActionPreference = "Stop"

$ApiBaseUrl = "http://127.0.0.1:8000"

function Convert-SecureStringToPlainText {
    param (
        [Parameter(Mandatory = $true)]
        [Security.SecureString] $SecureString
    )

    $Bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($SecureString)
    try {
        [Runtime.InteropServices.Marshal]::PtrToStringBSTR($Bstr)
    }
    finally {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($Bstr)
    }
}

Write-Host "HomeHub API auth test"
Write-Host "API: $ApiBaseUrl"
Write-Host ""

$Username = Read-Host "Username"
$SecurePassword = Read-Host "Password" -AsSecureString
$Password = Convert-SecureStringToPlainText -SecureString $SecurePassword

$LoginBody = @{
    username = $Username
    password = $Password
} | ConvertTo-Json

Write-Host ""
Write-Host "1/3 Login password..."
$LoginResponse = Invoke-RestMethod `
    -Method Post `
    -Uri "$ApiBaseUrl/auth/login" `
    -ContentType "application/json" `
    -Body $LoginBody

Write-Host "Password OK. OTP challenge received."

$OtpCode = Read-Host "OTP code"
$OtpBody = @{
    challenge_token = $LoginResponse.challenge_token
    code = $OtpCode
} | ConvertTo-Json

Write-Host ""
Write-Host "2/3 Validate OTP..."
$OtpResponse = Invoke-RestMethod `
    -Method Post `
    -Uri "$ApiBaseUrl/auth/otp" `
    -ContentType "application/json" `
    -Body $OtpBody

Write-Host "OTP OK. Access token received."

Write-Host ""
Write-Host "3/3 Test /auth/me..."
$MeResponse = Invoke-RestMethod `
    -Method Get `
    -Uri "$ApiBaseUrl/auth/me" `
    -Headers @{ Authorization = "Bearer $($OtpResponse.access_token)" }

Write-Host ""
Write-Host "Authenticated user:"
$MeResponse | Format-List
