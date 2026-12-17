# SLEX Tiled 1.3. Player operations are limited to verified binary packages.
# The launcher and these scripts are never replaced by a downloaded game.
[CmdletBinding()]
param(
    [ValidateSet('Update','Rollback','Channel','Recover')][string]$Action='Update',
    [string]$FailedId=''
)
Set-StrictMode -Version 2.0
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.IO.Compression
$clientPath=$PSScriptRoot
$gameRoot=[IO.Path]::GetDirectoryName($PSScriptRoot)
$games=Join-Path $gameRoot 'Games'
$state=Join-Path $gameRoot 'Releases'
$utf8=[Text.UTF8Encoding]::new($false,$true)
$idPattern='\A[0-9]{8}-[0-9]{6}-[0-9a-f]{8}-[0-9a-f]{6}\z'
$runtimeNames=@('SLEX Tiled.exe','SLEX.exe','nhdefkey.dll','nh340key.dll','nhraykey.dll','nhshare','BuildId.txt','Revision.txt')

function Confirm-Condition($Condition,[string]$Message) {
    if (!$Condition) { throw $Message }
}
function Test-Id($Value) {
    return $Value -is [string] -and $Value -cmatch $idPattern
}
function Test-Integer($Value) {
    return $Value -is [int] -or $Value -is [long]
}
function Test-Entry([string]$Path,[bool]$IsFolder=$false) {
    try { $a=[IO.File]::GetAttributes($Path) }
    catch [IO.FileNotFoundException] { return $false }
    catch [IO.DirectoryNotFoundException] { return $false }
    Confirm-Condition (!(($a -band [IO.FileAttributes]::ReparsePoint)) -and
        [bool]($a -band [IO.FileAttributes]::Directory) -eq $IsFolder) "Unexpected link or file type at $Path"
    return $true
}
function Read-Small([string]$Path,[string]$Fallback='',[int]$Max=1048576) {
    if (!(Test-Entry $Path)) { return $Fallback }
    Confirm-Condition ([IO.FileInfo]::new($Path).Length -le $Max) 'Oversized updater metadata.'
    return [IO.File]::ReadAllText($Path,$utf8).TrimEnd([char[]]"`r`n")
}
function Write-State([string]$Name,[string]$Data) {
    $dst=Join-Path $state $Name
    $tmp=Join-Path $state ([guid]::NewGuid().ToString('N'))
    try {
        [IO.File]::WriteAllText($tmp,$Data+"`n",$utf8)
        if (Test-Entry $dst) {
            [IO.File]::Replace($tmp,$dst,"$tmp.bak")
        } else { [IO.File]::Move($tmp,$dst) }
    } finally {
        [IO.File]::Delete($tmp)
        [IO.File]::Delete("$tmp.bak")
    }
}
function Read-Selection([string]$Name,[string]$Fallback) {
    $s=Read-Small (Join-Path $state $Name) $Fallback 64
    Confirm-Condition ($s -ceq 'original' -or (Test-Id $s)) "Invalid selection in $Name."
    return $s
}
function Read-Ids([string]$Name) {
    $s=Read-Small (Join-Path $state $Name)
    if ($s) {
        foreach ($id in ($s -split '\r?\n')) {
            Confirm-Condition ($id -ceq 'original' -or (Test-Id $id)) "Invalid release in $Name."
            $id
        }
    }
}
function Read-Channel {
    # An explicit preference survives switching versions and rolling back.
    # Older launchers had no bundled preference and defaulted to stable.
    $path=Join-Path $state 'CHANNEL'
    if (!(Test-Entry $path)) { $path=Join-Path (Get-Game 'original') 'Channel.txt' }
    $s=Read-Small $path 'stable' 32
    Confirm-Condition ($s -cin @('stable','experimental')) 'Invalid update channel.'
    return $s
}
function Get-BuildChannel($Build) {
    # A 1.2 catalog may be cached or mixed with new releases. Its metadata
    # remains useful for withdrawals and rollback, never a 1.3 update target.
    if (!$Build.PSObject.Properties['track']) { return 'legacy' }
    Confirm-Condition ($Build.track -is [string] -and $Build.track -cin @('official','experimental')) 'Unknown release source.'
    if ($Build.track -ceq 'official') { return 'stable' }
    return 'experimental'
}
function Confirm-BuildChannel([string]$Game,$Build) {
    $expected=Get-BuildChannel $Build
    Confirm-Condition ($expected -cne 'legacy' -and (Read-Small (Join-Path $Game 'Channel.txt') '' 32) -ceq $expected) 'Unexpected package channel.'
}
function Get-Digest([string]$Path) {
    Confirm-Condition (Test-Entry $Path) "Missing runtime file at $Path"
    $stream=[IO.File]::OpenRead($Path)
    try {
        $sha=[Security.Cryptography.SHA256]::Create()
        try { return [BitConverter]::ToString($sha.ComputeHash($stream)).Replace('-','').ToLowerInvariant() }
        finally { $sha.Dispose() }
    } finally { $stream.Dispose() }
}
function Copy-Bounded($Source,$Destination,[long]$Limit) {
    $buf=[byte[]]::new(65536)
    [long]$total=0
    $timer=[Diagnostics.Stopwatch]::StartNew()
    while (($n=$Source.Read($buf,0,$buf.Length)) -gt 0) {
        $total+=$n
        Confirm-Condition ($total -le $Limit) 'File exceeds the declared size limit.'
        Confirm-Condition ($timer.Elapsed.TotalMinutes -lt 15) 'Transfer timed out.'
        $Destination.Write($buf,0,$n)
    }
    return $total
}
function Receive-GitHubFile([uri]$Url,[string]$Path,[long]$Limit) {
    [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12
    for ($i=0;$i -le 2;$i++) {
        Confirm-Condition ($Url.Scheme -ceq 'https' -and $Url.IsDefaultPort -and !$Url.UserInfo -and
            $Url.Host -cin @('github.com','raw.githubusercontent.com','release-assets.githubusercontent.com','objects.githubusercontent.com')) 'Unexpected download location.'
        $req=[Net.HttpWebRequest]::Create($Url)
        $req.UserAgent='SLEX-Tiled/1.3'
        $req.Timeout=30000
        $req.ReadWriteTimeout=30000
        $req.AllowAutoRedirect=$false
        $req.UseDefaultCredentials=$false
        try { $response=$req.GetResponse() }
        catch {
            if ($_.Exception -is [Net.WebException] -and $_.Exception.Response) { $_.Exception.Response.Close() }
            throw 'GitHub download failed. Check your connection, public repository access and published releases. Private repositories require manual downloads.'
        }
        try {
            if ([int]$response.StatusCode -in @(301,302,303,307,308)) {
                $Url=[uri]::new($Url,$response.Headers['Location'])
                continue
            }
            Confirm-Condition ([int]$response.StatusCode -eq 200 -and $response.ContentLength -le $Limit) 'Invalid GitHub download.'
            $dst=[IO.File]::Open($Path,[IO.FileMode]::CreateNew)
            try {
                $len=Copy-Bounded $response.GetResponseStream() $dst $Limit
                Confirm-Condition ($len -gt 0 -and ($response.ContentLength -lt 0 -or $response.ContentLength -eq $len)) 'Incomplete download.'
            } finally { $dst.Dispose() }
            return
        } finally { $response.Close() }
    }
    throw 'Too many download redirects.'
}
function Read-Catalog([string]$Path) {
    $index=ConvertFrom-Json -InputObject (Read-Small $Path)
    Confirm-Condition ((Test-Integer $index.schema) -and $index.schema -eq 1 -and
        (Test-Integer $index.epoch) -and $index.epoch -ge 0 -and
        $index.withdrawn -is [array] -and $index.withdrawn.Count -le 10000 -and
        $index.builds -is [pscustomobject]) 'Unsupported update catalog.'
    foreach ($id in $index.withdrawn) { Confirm-Condition (Test-Id $id) 'Invalid withdrawal record.' }
    foreach ($p in $index.builds.PSObject.Properties) {
        $b=$p.Value
        Confirm-Condition ((Test-Id $p.Name) -and $b.sha256 -is [string] -and $b.sha256 -cmatch '\A[a-f0-9]{64}\z' -and
            (Test-Integer $b.bytes) -and $b.bytes -gt 0 -and $b.bytes -le 256MB -and
            $b.revision -is [string] -and $b.revision -cmatch '\A[a-f0-9]{40}\z' -and
            $b.port -is [string] -and $b.port -cmatch '\A[a-f0-9]{40}\z' -and
            $b.subject -is [string]) 'Malformed release metadata.'
    }
    foreach ($channel in @('stable','experimental')) {
        $id=$index.$channel
        if ($null -ne $id) {
            Confirm-Condition ((Test-Id $id) -and $index.builds.PSObject.Properties[$id] -and
                $index.withdrawn -cnotcontains $id) 'Broken channel selection.'
            $build=$index.builds.$id
            $track=Get-BuildChannel $build
            if ($track -ceq 'legacy') { continue }
            Confirm-Condition ($track -ceq $channel) 'The catalog points to a build from another channel.'
            Confirm-Condition ((Test-Integer $build.missing) -and $build.missing -ge 0 -and
                (Test-Integer $build.review) -and $build.review -ge 0) 'Invalid artwork report.'
            if ($channel -ceq 'stable') {
                Confirm-Condition ($index.promotions -is [array] -and $index.promotions -ccontains $id -and
                    $build.upstream_tag -is [string] -and $build.upstream_tag -cmatch '^[a-zA-Z0-9][a-zA-Z0-9._-]{0,79}$' -and
                    $build.missing -eq 0 -and $build.review -eq 0) 'Stable release approval or artwork review is incomplete.'
            }
        }
    }
    return $index
}
function Get-Game([string]$Id) {
    Confirm-Condition ($Id -ceq 'original' -or (Test-Id $Id)) 'Invalid build ID.'
    $dir=Join-Path $games $Id
    $game=Join-Path $dir 'SLEX'
    Confirm-Condition ((Test-Entry $dir $true) -and (Test-Entry $game $true) -and
        (Test-Entry (Join-Path $game 'save') $true)) "Missing game at $dir"
    return $game
}
function Test-Installed([string]$Id,$Build=$null) {
    $game=Get-Game $Id
    $actual=Read-Small (Join-Path $game 'BuildId.txt') '' 64
    Confirm-Condition ((Test-Id $actual) -and ($Id -ceq 'original' -or $actual -ceq $Id)) 'Invalid installed build ID.'
    if ($null -ne $Build) {
        Confirm-Condition ((Read-Small (Join-Path $game 'Revision.txt') '' 64) -ceq $Build.revision) 'Game revision changed.'
        Confirm-BuildChannel $game $Build
    }
    if ($Id -ceq 'original') {
        foreach ($name in $runtimeNames) { Confirm-Condition (Test-Entry (Join-Path $game $name)) "Missing original $name" }
    } else {
        $receipt=ConvertFrom-Json -InputObject (Read-Small (Join-Path (Join-Path $games $Id) 'receipt.json'))
        if ($null -ne $Build) { Confirm-Condition ($receipt.sha256 -ceq $Build.sha256) 'Installed release checksum changed.' }
        foreach ($name in $runtimeNames) {
            Confirm-Condition ((Get-Digest (Join-Path $game $name)) -ceq $receipt.hashes.$name) "Changed runtime file $name. Back up your saves before repair."
        }
        if ($receipt.hashes.PSObject.Properties['Channel.txt']) {
            Confirm-Condition ((Get-Digest (Join-Path $game 'Channel.txt')) -ceq $receipt.hashes.'Channel.txt') 'Changed runtime file Channel.txt.'
        }
    }
}
function Expand-Game([string]$Path,[string]$Dest,[string]$Id,$Build) {
    Confirm-Condition ([IO.FileInfo]::new($Path).Length -eq $Build.bytes -and
        (Get-Digest $Path) -ceq $Build.sha256) 'Download checksum or size mismatch.'
    $game=Join-Path $Dest 'SLEX'
    [void][IO.Directory]::CreateDirectory($game)
    $seen=@{}
    $total=0L
    $src=[IO.File]::OpenRead($Path)
    try {
        $zip=[IO.Compression.ZipArchive]::new($src,[IO.Compression.ZipArchiveMode]::Read)
        try {
            Confirm-Condition ($zip.Entries.Count -le 256) 'Too many entries in the game archive.'
            foreach ($entry in $zip.Entries) {
                $full=$entry.FullName
                $mode=($entry.ExternalAttributes -shr 16) -band 0xf000
                Confirm-Condition ($mode -in @(0,0x4000,0x8000) -and !($entry.ExternalAttributes -band 1024) -and
                    !$seen.ContainsKey($full.TrimEnd('/'))) 'Duplicate or linked archive entry.'
                $seen[$full.TrimEnd('/')]=$true
                if ($full -cin @('SLEX/','SLEX/save/')) {
                    Confirm-Condition ($entry.Length -eq 0) 'Unexpected data in a game folder.'
                    continue
                }
                Confirm-Condition ($mode -ne 0x4000 -and $full -cmatch '\ASLEX/[A-Za-z0-9][A-Za-z0-9 ._-]{0,127}\z') 'Unsafe archive path.'
                $name=$full.Substring(5)
                Confirm-Condition ($name -notmatch '[. ]$' -and $name -notmatch '^(CON|AUX|NUL|PRN|COM[0-9]|LPT[0-9]) *(\.|$)' -and
                    $name -ne 'save') 'Invalid Windows filename.'
                $total+=$entry.Length
                Confirm-Condition ($entry.Length -le 192MB -and $total -le 768MB) 'Game archive exceeds size limit.'
                $stream=$entry.Open()
                try {
                    $file=[IO.File]::Open((Join-Path $game $name),[IO.FileMode]::CreateNew)
                    try {
                        $len=Copy-Bounded $stream $file $entry.Length
                        Confirm-Condition ($len -eq $entry.Length) 'Truncated game file.'
                    } finally { $file.Dispose() }
                } finally { $stream.Dispose() }
            }
        } finally { $zip.Dispose() }
    } finally { $src.Dispose() }
    Confirm-Condition ($seen.ContainsKey('SLEX/save')) 'Game archive lacks its save directory.'
    [void][IO.Directory]::CreateDirectory((Join-Path $game 'save'))
    Confirm-Condition ((Read-Small (Join-Path $game 'BuildId.txt') '' 64) -ceq $Id -and
        (Read-Small (Join-Path $game 'Revision.txt') '' 64) -ceq $Build.revision) 'Unexpected game identity.'
    Confirm-BuildChannel $game $Build
    $hashes=@{}
    foreach ($name in ($runtimeNames+@('Channel.txt'))) {
        $f=Join-Path $game $name
        Confirm-Condition ([IO.FileInfo]::new($f).Length -gt 0) "Missing game file $name"
        $hashes[$name]=Get-Digest $f
    }
    $receipt=ConvertTo-Json -InputObject @{sha256=$Build.sha256;hashes=$hashes}
    [IO.File]::WriteAllText((Join-Path $Dest 'receipt.json'),$receipt,$utf8)
}
function Set-Game([string]$From,[string]$To,[bool]$NewInstall,[string[]]$Blocked) {
    Confirm-Condition ($Blocked -cnotcontains $To) 'Cannot activate a withdrawn build.'
    $history=@()
    if ($Blocked -cnotcontains $From) { $history+=$From }
    foreach ($id in (Read-Ids 'HISTORY')) {
        if ($id -cne $From -and $id -cne $To -and $Blocked -cnotcontains $id) { $history+=$id }
    }
    Write-State 'HISTORY' ($history -join "`n")
    if ($NewInstall) { Write-State 'PENDING' $To }
    else { [IO.File]::Delete((Join-Path $state 'PENDING')) }
    Write-State 'CURRENT' $To
    [Console]::WriteLine("Selected $To. Each build keeps its own saves.")
}
function Restore-Game([string]$From,[string[]]$Blocked) {
    $choices=@(Read-Ids 'HISTORY')+@('original')
    foreach ($id in $choices) {
        if ($id -ceq $From -or $Blocked -ccontains $id) { continue }
        try { Test-Installed $id }
        catch { [Console]::WriteLine("Skipping unavailable or damaged build $id."); continue }
        Set-Game $From $id $false $Blocked
        return
    }
    throw 'No earlier usable build is available. Use Update to check for a replacement.'
}
function Install-Channel([string]$CurrentId,[string]$Ring,[string]$Stage,[string[]]$Known) {
    $repo=Read-Small (Join-Path $clientPath 'repository.txt') '' 128
    Confirm-Condition ($repo -cmatch '\A[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?/SLEX-Tiled\z') 'This preview has no configured public update repository. Offline Play is available.'
    [Console]::WriteLine("Checking $Ring releases for $repo ...")
    $manifest=Join-Path $Stage 'channels.json'
    Receive-GitHubFile "https://raw.githubusercontent.com/$repo/channels/channels.json" $manifest 1MB
    $index=Read-Catalog $manifest
    $cache=Join-Path $state 'channels.json'
    if (Test-Entry $cache) {
        $old=Read-Catalog $cache
        Confirm-Condition ($index.epoch -gt $old.epoch -or ($index.epoch -eq $old.epoch -and
            (Read-Small $manifest) -ceq (Read-Small $cache))) 'Stale or conflicting update data. Retry later.'
        foreach ($existing in $old.builds.PSObject.Properties) {
            $next=$index.builds.PSObject.Properties[$existing.Name]
            Confirm-Condition (!$next -or $next.Value.sha256 -ceq $existing.Value.sha256) 'Existing release IDs cannot be republished.'
        }
    }
    $original=Read-Small (Join-Path (Get-Game 'original') 'BuildId.txt') '' 64
    Confirm-Condition (Test-Id $original) 'Invalid original build ID.'
    $blocked=@($index.withdrawn)
    if ($blocked -ccontains $original) { $blocked+='original' }
    foreach ($id in $Known) { Confirm-Condition ($blocked -ccontains $id) 'Stale withdrawal history.' }
    Write-State 'WITHDRAWN' ($blocked -join "`n")
    Write-State 'channels.json' (Read-Small $manifest)
    if ($blocked -ccontains $CurrentId) {
        [Console]::WriteLine('The selected release was withdrawn. Checking previous builds.')
        try { Restore-Game $CurrentId $blocked; return }
        catch { [Console]::WriteLine('No previous build available. Checking for a replacement.') }
    }
    $target=$index.$Ring
    if ($null -eq $target) {
        if ($Ring -ceq 'stable') { throw 'No approved stable release yet. Official candidates require manual approval. Check again later.' }
        throw 'No experimental build is available. Check again later.'
    }
    $build=$index.builds.$target
    $track=Get-BuildChannel $build
    Confirm-Condition ($track -cne 'legacy') "No 1.3 $Ring update yet. Older packages cannot replace this build."
    if ($Ring -ceq 'stable') {
        [Console]::WriteLine("Approved official release "+$build.upstream_tag)
    }
    if ($Ring -ceq 'experimental' -and ($build.review -or $build.missing)) {
        [Console]::WriteLine("Experimental artwork pending review: $($build.review). Missing designs: $($build.missing).")
    }
    $subject=($build.subject -replace '[\p{C}]',' ').Trim()
    [Console]::WriteLine("Upstream "+$build.revision.Substring(0,12)+"  "+$subject.Substring(0,[Math]::Min(200,$subject.Length)))
    if ($target -ceq $original) { $target='original' }
    if ($target -ceq $CurrentId) {
        Test-Installed $target $build
        [Console]::WriteLine("Already up to date on $Ring.")
        return
    }
    $dir=Join-Path $games $target
    $fresh=!(Test-Entry $dir $true)
    if ($fresh) {
        Confirm-Condition (Test-Id $target) 'Missing original game directory.'
        $archive=Join-Path $Stage 'game.zip'
        [Console]::WriteLine("Downloading "+[Math]::Ceiling($build.bytes/1MB)+" MiB ...")
        Receive-GitHubFile "https://github.com/$repo/releases/download/tiled-$target/SLEX-Game.zip" $archive $build.bytes
        [Console]::WriteLine('Checking SHA-256, game files and save folder ...')
        $payload=Join-Path $Stage 'payload'
        Expand-Game $archive $payload $target $build
        [IO.Directory]::Move($payload,$dir)
    } else { Test-Installed $target $build }
    Set-Game $CurrentId $target $fresh $blocked
}
function Invoke-Client([string]$Operation,[string]$Failed='') {
    Confirm-Condition (Test-Entry $games $true) 'Missing Games folder. Extract the entire ZIP.'
    if (!(Test-Entry $state $true)) { [void][IO.Directory]::CreateDirectory($state) }
    $lock=Join-Path $state 'update.lock'
    [void](Test-Entry $lock)
    try { $handle=[IO.File]::Open($lock,[IO.FileMode]::OpenOrCreate,[IO.FileAccess]::Write,[IO.FileShare]::None) }
    catch { throw 'Could not start an update. Check folder permissions or wait for the active update.' }
    try {
        $active=Read-Selection 'CURRENT' 'original'
        $blocked=@(Read-Ids 'WITHDRAWN')
        switch ($Operation) {
            'Channel' {
                $next=if ((Read-Channel) -ceq 'stable') { 'experimental' } else { 'stable' }
                Write-State 'CHANNEL' $next
                [Console]::WriteLine("Selected $next. Press Update to install this channel.")
            }
            'Rollback' { Restore-Game $active $blocked }
            'Recover' {
                Confirm-Condition ((Test-Id $Failed) -and $Failed -ceq $active -and
                    (Read-Selection 'PENDING' 'original') -ceq $Failed) 'No matching failed first launch. Selection unchanged.'
                Restore-Game $active ($blocked+@($Failed))
            }
            'Update' {
                $stage=Join-Path $games ('.stage-'+[guid]::NewGuid().ToString('N'))
                [void][IO.Directory]::CreateDirectory($stage)
                try { Install-Channel $active (Read-Channel) $stage $blocked }
                finally { [IO.Directory]::Delete($stage,$true) }
            }
            default { throw 'Unknown updater operation.' }
        }
    } finally { $handle.Dispose() }
}
if ($MyInvocation.InvocationName -ne '.') {
    [Console]::OutputEncoding=$utf8
    try { Invoke-Client $Action $FailedId }
    catch { [Console]::WriteLine('Update stopped. '+$_.Exception.Message); exit 1 }
    exit 0
}
