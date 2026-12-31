BeforeAll {
    $detect = Join-Path $PSScriptRoot 'Detect-WindowsUpdateService.ps1'
    $repair = Join-Path $PSScriptRoot 'Repair-WindowsUpdateService.ps1'

    # Stand-ins, so the tests never touch a real service and also run on a Mac.
    function Get-Service { param($Name, $ErrorAction) }
    function Set-Service { param($Name, $StartupType, $ErrorAction) }
}

Describe 'Detect-WindowsUpdateService' {
    It 'reports a problem when the service is disabled' {
        Mock Get-Service { @{ StartType = 'Disabled' } }
        & $detect
        $LASTEXITCODE | Should -Be 1
    }

    It 'reports healthy when the service can start' {
        Mock Get-Service { @{ StartType = 'Manual' } }
        & $detect
        $LASTEXITCODE | Should -Be 0
    }

    It 'does not ask for a repair when the service is missing' {
        Mock Get-Service { $null }
        & $detect
        $LASTEXITCODE | Should -Be 0
    }
}

Describe 'Repair-WindowsUpdateService' {
    BeforeEach {
        $fakeService = @{ StartType = 'Disabled' }
        Mock Get-Service { $fakeService }
        Mock Set-Service { $fakeService.StartType = 'Manual' }
    }

    It 'repairs a disabled service' {
        & $repair
        $LASTEXITCODE | Should -Be 0
        Should -Invoke Set-Service -Times 1 -Exactly -ParameterFilter {
            $Name -eq 'wuauserv' -and $StartupType -eq 'Manual'
        }
    }

    It 'changes nothing when the service is healthy' {
        $fakeService.StartType = 'Manual'
        & $repair
        $LASTEXITCODE | Should -Be 0
        Should -Invoke Set-Service -Times 0 -Exactly
    }

    It 'changes nothing with -WhatIf' {
        & $repair -WhatIf
        $LASTEXITCODE | Should -Be 0
        $fakeService.StartType | Should -Be 'Disabled'
        Should -Invoke Set-Service -Times 0 -Exactly
    }

    It 'reports a failure when the change does not work' {
        Mock Set-Service { throw 'Access is denied' }
        & $repair
        $LASTEXITCODE | Should -Be 1
    }
}