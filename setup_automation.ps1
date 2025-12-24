$TaskName = "LinkedIn Job Tracker"
$ScriptPath = "$PSScriptRoot\run_scheduler.bat"
$WorkDir = "$PSScriptRoot"

Write-Host "Setting up Daily Automation for: $TaskName"
Write-Host "Target Script: $ScriptPath"

# Check if task exists
$TaskExists = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue

if ($TaskExists) {
    Write-Host "Task already exists. Updating..."
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
}

# Create Action
$Action = New-ScheduledTaskAction -Execute $ScriptPath -WorkingDirectory $WorkDir

# Create Trigger (Daily at 9:00 AM)
$Trigger = New-ScheduledTaskTrigger -Daily -At 9:00AM

# Create Settings (Allow running on battery, wake to run)
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

# Register Task
Register-ScheduledTask -Action $Action -Trigger $Trigger -Settings $Settings -TaskName $TaskName -Description "Runs LinkedIn Job Tracker daily"

Write-Host "Success! The tracker will now run every day at 9:00 AM."
Write-Host "You can close this window."
Pause
