$file = "c:\Users\Vijay Kumar Sharma\OneDrive\Desktop\AI-AGENT\app\frontend\src\pages\Generator.js"
$content = Get-Content $file -Raw
$content = $content -replace '\{/\* Message Box Dialog \*/\s*\}', '{/* Message Box Dialog */}'
$content = $content -replace '\</div\s+\>', '</div>'
Set-Content $file -Value $content -NoNewline
Write-Host "Fixed syntax errors in Generator.js"
