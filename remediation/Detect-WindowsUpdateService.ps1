# Detection: is the Windows Update service disabled?
# Exit 1 = problem found, Intune runs the repair script. Exit 0 = healthy.

$service = Get-Service -Name 'wuauserv' -ErrorAction SilentlyContinue

if ($null -eq $service) {
    Write-Output 'Windows Update service was not found. No repair is attempted.'
    exit 0
}

if ($service.StartType -eq 'Disabled') {
    Write-Output 'Windows Update service is disabled.'
    exit 1
}

Write-Output "Windows Update service is not disabled. Start type: $($service.StartType)"
exit 0