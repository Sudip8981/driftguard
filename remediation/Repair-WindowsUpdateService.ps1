# Repair: let the Windows Update service start again.
# To undo: Set-Service -Name 'wuauserv' -StartupType Disabled
[CmdletBinding(SupportsShouldProcess)]
param()

try {
    $service = Get-Service -Name 'wuauserv' -ErrorAction Stop

    if ($service.StartType -ne 'Disabled') {
        Write-Output 'Nothing to repair.'
        exit 0
    }

    if (-not $PSCmdlet.ShouldProcess('wuauserv', 'Change start type from Disabled to Manual')) {
        exit 0
    }

    Set-Service -Name 'wuauserv' -StartupType Manual -ErrorAction Stop

    $service = Get-Service -Name 'wuauserv' -ErrorAction Stop
    if ($service.StartType -eq 'Disabled') {
        Write-Output 'Repair failed: the service is still disabled.'
        exit 1
    }

    Write-Output 'Repaired: the start type is now Manual.'
    exit 0
}
catch {
    Write-Output "Repair failed: $($_.Exception.Message)"
    exit 1
}