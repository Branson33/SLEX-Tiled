# Uses only disposable files and simulated downloads. No Pester required.
$ErrorActionPreference='Stop'
$lab=Join-Path ([IO.Path]::GetTempPath()) ('SLEX client '+[guid]::NewGuid().ToString('N'))
$client=Join-Path $lab 'Client'
[void][IO.Directory]::CreateDirectory($client)
try {
    [IO.File]::Copy((Join-Path $PSScriptRoot 'Update.ps1'),(Join-Path $client 'Update.ps1'))
    . (Join-Path $client 'Update.ps1')
    if ($gameRoot -ne $lab) { throw 'Expected isolated test folder.' }
    $one='20261217-035200-13efc660-79de12'
    $two='20261218-035200-13efc661-79de13'
    $three='20261219-035200-13efc662-79de14'
    $rev='a'*40
    $old=Join-Path (Join-Path $games 'original') 'SLEX'
    [void][IO.Directory]::CreateDirectory((Join-Path $old 'save'))
    function Content([string]$Name,[string]$Id) {
        if ($Name -eq 'BuildId.txt') { return $Id }
        if ($Name -eq 'Revision.txt') { return $rev }
        return 'test'+$Id
    }
    foreach ($name in $runtimeNames) { [IO.File]::WriteAllText((Join-Path $old $name),(Content $name $one)) }
    $player=Join-Path (Join-Path $old 'save') 'player'
    [IO.File]::WriteAllText($player,'existing save')
    function Fail-Expected([scriptblock]$Body,[string]$Reason) {
        try { & $Body }
        catch {
            if ($_.Exception.Message -notmatch $Reason) { throw }
            return
        }
        throw "Expected failure matching $Reason"
    }
    $record=@{schema=1;epoch=1;stable=$one;experimental=$two;withdrawn=@();builds=@{}}
    function New-TestBuild([string]$Id,[string]$Extra='') {
        $zipfile=Join-Path $lab "$Id.zip"
        $out=[IO.File]::Create($zipfile)
        $zip=[IO.Compression.ZipArchive]::new($out,[IO.Compression.ZipArchiveMode]::Create)
        try {
            [void]$zip.CreateEntry('SLEX/save/')
            foreach ($name in ($runtimeNames+@('defaults.nh'))) {
                $file=$zip.CreateEntry('SLEX/'+$name).Open()
                $data=$utf8.GetBytes((Content $name $Id))
                $file.Write($data,0,$data.Length)
                $file.Dispose()
            }
            if ($Extra) { [void]$zip.CreateEntry($Extra) }
        } finally { $zip.Dispose(); $out.Dispose() }
        $record.builds[$Id]=@{sha256=(Get-Digest $zipfile);bytes=[IO.FileInfo]::new($zipfile).Length;revision=$rev;port=$rev;subject='Test release'}
    }
    function Receive-GitHubFile([uri]$Url,[string]$Path,[long]$Limit) {
        if ($Url.Host -eq 'raw.githubusercontent.com') {
            if ($Url.AbsolutePath -ne '/tester/SLEX-Tiled/channels/channels.json') { throw 'Wrong channel path.' }
            [IO.File]::WriteAllText($Path,(ConvertTo-Json -InputObject $record -Depth 8),$utf8)
        } elseif ($Url.AbsolutePath -match '^/tester/SLEX-Tiled/releases/download/tiled-([^/]+)/SLEX-Game.zip$') {
            [IO.File]::Copy((Join-Path $lab ($Matches[1]+'.zip')),$Path)
        } else { throw 'Unexpected URL.' }
    }
    New-TestBuild $one
    New-TestBuild $two
    Fail-Expected { Invoke-Client Update } 'no configured'
    [IO.File]::WriteAllText((Join-Path $client 'repository.txt'),'tester/SLEX-Tiled')
    Invoke-Client Update
    Invoke-Client Channel
    Invoke-Client Update
    $next=Get-Game $two
    $settings=Join-Path $next 'defaults.nh'
    [IO.File]::WriteAllText($settings,'custom')
    Fail-Expected { Invoke-Client Recover $three } 'No matching'
    Invoke-Client Recover $two
    Confirm-Condition ((Read-Selection CURRENT original) -ceq 'original') 'First launch recovery failed.'
    Invoke-Client Update
    Confirm-Condition ((Read-Selection CURRENT original) -ceq $two -and (Read-Small $settings) -ceq 'custom') 'Reactivation failed.'
    Invoke-Client Rollback
    Confirm-Condition ((Read-Selection CURRENT original) -ceq 'original') 'Rollback failed.'
    Invoke-Client Update
    $record.epoch=2
    $record.experimental=$one
    $record.withdrawn=@($two)
    Invoke-Client Update
    Confirm-Condition ((Read-Selection CURRENT original) -ceq 'original') 'Withdrawal failed.'
    $record.epoch=1
    Fail-Expected { Invoke-Client Update } 'stale'
    $record.epoch=3
    $record.experimental=$three
    New-TestBuild $three 'SLEX/../unexpected'
    Fail-Expected { Invoke-Client Update } 'Unsafe archive'
    [IO.File]::WriteAllText((Join-Path $lab "$three.zip"),'bad')
    Fail-Expected { Invoke-Client Update } 'checksum'
    Confirm-Condition ((Read-Small $player) -ceq 'existing save' -and (Read-Small $settings) -ceq 'custom') 'Player data changed.'
    [IO.File]::WriteAllText((Join-Path $next 'SLEX.exe'),'tamper')
    Fail-Expected { Test-Installed $two } 'Changed runtime'
    Confirm-Condition ((Read-Selection CURRENT original) -ceq 'original') 'Failed update switched game.'
    [Console]::WriteLine('PASS offline client staging, channels, save/config preservation, recovery, rollback, withdrawals, stale catalogs, traversal, damaged download and runtime integrity.')
} finally { [IO.Directory]::Delete($lab,$true) }
