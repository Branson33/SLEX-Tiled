# Run from a clean, credential-free windows-latest job with shell: powershell.
[CmdletBinding()]
param([Parameter(Mandatory)][string]$Archive)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$zip = (Resolve-Path -LiteralPath $Archive).Path
if ($PSVersionTable.PSEdition -ne 'Desktop') {
    # Windows PowerShell supports compiling a GUI probe with no attached terminal.
    & "$env:WINDIR\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -NonInteractive -File $PSCommandPath -Archive $zip
    if ($LASTEXITCODE -ne 0) { throw "Windows smoke test failed ($LASTEXITCODE)" }
    return
}
$probe = @'
using System;
using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;

public static class SlexSmoke {
    delegate bool Enumerate(IntPtr hwnd, IntPtr param);
    [DllImport("user32.dll")] static extern bool EnumWindows(Enumerate proc, IntPtr param);
    [DllImport("user32.dll")] static extern IntPtr GetDlgItem(IntPtr parent, int child);
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr hwnd);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr hwnd, out int id);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr hwnd, StringBuilder buffer, int length);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr hwnd, StringBuilder buffer, int length);
    [DllImport("user32.dll", CharSet=CharSet.Unicode, SetLastError=true)]
    static extern IntPtr SendMessageTimeout(IntPtr hwnd, uint message, IntPtr wp, IntPtr lp, uint flags, uint timeout, out IntPtr result);
    [DllImport("kernel32.dll", CharSet=CharSet.Unicode, SetLastError=true)] static extern IntPtr CreateJobObject(IntPtr sa, string name);
    [StructLayout(LayoutKind.Sequential)]
    struct ExtendedLimits {
        public long ProcessTime, JobTime;
        public uint LimitFlags;
        public UIntPtr MinWorkingSet, MaxWorkingSet;
        public uint ActiveProcesses;
        public UIntPtr Affinity;
        public uint Priority, Scheduling;
        public ulong ReadOps, WriteOps, OtherOps, ReadBytes, WriteBytes, OtherBytes;
        public UIntPtr ProcessMemory, JobMemory, PeakProcessMemory, PeakJobMemory;
    }
    [DllImport("kernel32.dll")] static extern bool SetInformationJobObject(IntPtr job, int kind, ref ExtendedLimits limits, int size);
    [DllImport("kernel32.dll", SetLastError=true)] static extern bool AssignProcessToJobObject(IntPtr job, IntPtr process);
    [DllImport("kernel32.dll")] static extern bool IsProcessInJob(IntPtr process, IntPtr job, out bool inside);
    [DllImport("kernel32.dll")] static extern bool TerminateJobObject(IntPtr job, uint exitCode);
    [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr handle);
    [DllImport("kernel32.dll", SetLastError=true)] static extern bool AttachConsole(int id);
    [DllImport("kernel32.dll")] static extern bool FreeConsole();
    [DllImport("kernel32.dll")] static extern IntPtr GetConsoleWindow();
    static void Require(bool ok, string why) {
        if (!ok) throw new InvalidOperationException(why);
    }
    [DllImport("user32.dll")] static extern bool EnumChildWindows(IntPtr parent, Enumerate proc, IntPtr param);
    [DllImport("user32.dll", CharSet=CharSet.Unicode, EntryPoint="SendMessageTimeoutW")]
    static extern IntPtr ReadText(IntPtr hwnd, uint msg, IntPtr length, StringBuilder buf, uint flags, uint timeout, out IntPtr result);
    // Only inspect a dialog in the exact job and executable being tested.
    static string DialogText(IntPtr window) {
        var text = new StringBuilder();
        EnumChildWindows(window, delegate(IntPtr child, IntPtr ignored) {
            var cls = new StringBuilder(80);
            GetClassName(child, cls, cls.Capacity);
            if (cls.ToString() == "Static") {
                var body = new StringBuilder(512);
                IntPtr result;
                ReadText(child, 13, new IntPtr(body.Capacity), body, 2, 500, out result);
                text.Append(body.ToString()).Append(" ");
            }
            return text.Length < 1024;
        }, IntPtr.Zero);
        return text.ToString().Trim();
    }
    static IntPtr WaitFor(IntPtr job, Process hub, string cls, string image, out int owner) {
        var watch = Stopwatch.StartNew();
        while (watch.ElapsedMilliseconds < 30000) {
            Require(!hub.HasExited, "Launcher exited early.");
            IntPtr found = IntPtr.Zero;
            int pid = 0;
            string dialog = null;
            EnumWindows(delegate(IntPtr w, IntPtr ignored) {
                if (!IsWindowVisible(w)) return true;
                var text = new StringBuilder(256);
                GetClassName(w, text, text.Capacity);
                bool prompt = text.ToString() == "#32770";
                if (!prompt && text.ToString() != cls) return true;
                GetWindowText(w, text, text.Capacity);
                if (text.ToString() != "SLEX Tiled 1.3") return true;
                int id; GetWindowThreadProcessId(w, out id);
                try {
                    using (var p = Process.GetProcessById(id)) {
                        bool inside;
                        if (IsProcessInJob(p.Handle, job, out inside) && inside &&
                            String.Equals(p.MainModule.FileName, image, StringComparison.OrdinalIgnoreCase)) {
                            if (prompt) { dialog = DialogText(w); return false; }
                            found = w; pid = id; return false;
                        }
                    }
                } catch (ArgumentException) {} catch (InvalidOperationException) {} catch (Win32Exception) {}
                return true;
            }, IntPtr.Zero);
            if (dialog != null) throw new InvalidOperationException("Unexpected startup dialog in " + cls + " - " + dialog);
            if (found != IntPtr.Zero) { owner = pid; return found; }
            Thread.Sleep(100);
        }
        throw new TimeoutException("Missing visible window " + cls);
    }
    static void Send(IntPtr hwnd, uint message, int command) {
        IntPtr result;
        Require(SendMessageTimeout(hwnd, message, new IntPtr(command), IntPtr.Zero, 2, 5000, out result) != IntPtr.Zero,
                "Timed out waiting for the game window.");
    }
    public static int Main() {
        var job = CreateJobObject(IntPtr.Zero, null);
        Process hub = null;
        bool assigned = false;
        try {
            Require(job != IntPtr.Zero, "Could not create the test job.");
            // If CI terminates this probe, the last job handle closes and
            // the test processes stop even when finally cannot run.
            var limits = new ExtendedLimits { LimitFlags = 0x2000 }; // KILL_ON_JOB_CLOSE
            Require(SetInformationJobObject(job, 9, ref limits, Marshal.SizeOf(limits)),
                    "Could not configure automatic test cleanup.");
            var root = Path.GetFullPath("SLEX-Tiled");
            var launcher = Path.Combine(root, "SLEX Tiled.exe");
            var engine = Path.Combine(root, @"Games\original\SLEX\SLEX.exe");
            hub = Process.Start(new ProcessStartInfo(launcher) { UseShellExecute = false });
            assigned = AssignProcessToJobObject(job, hub.Handle);
            Require(assigned, "Could not isolate the test processes.");
            int id;
            var panel = WaitFor(job, hub, "SlexTiledLauncher13", launcher, out id);
            Require(id == hub.Id, "Unexpected launcher.");
            var channel = File.ReadAllText(Path.Combine(root, @"Games\original\SLEX\Channel.txt")).TrimEnd('\r','\n');
            Require(channel == "stable" || channel == "experimental", "Missing launch channel.");
            var caption = new StringBuilder(64);
            IntPtr result;
            Require(ReadText(GetDlgItem(panel,103),13,new IntPtr(caption.Capacity),caption,2,2000,out result) != IntPtr.Zero,
                    "The launcher channel button did not respond.");
            Require(caption.ToString() == (channel == "stable" ? "Channel: Stable" : "Channel: Experimental"),
                    "Incorrect launch channel.");
            Send(panel, 0x0111, 101); // WM_COMMAND / PLAY, BN_CLICKED
            var map = WaitFor(job, hub, "SlexTiled10", engine, out id);
            using (var game = Process.GetProcessById(id)) {
                // The GUI probe owns no console. Inspect only this job's engine.
                Require(AttachConsole(id), "Cannot inspect the private game console.");
                try {
                    for (int n = 0; n < 12; n++) {
                        Require(!hub.HasExited && !game.HasExited && IsWindowVisible(map), "Unexpected startup exit.");
                        Require(!IsWindowVisible(GetConsoleWindow()), "The game console was visible.");
                        Thread.Sleep(200);
                    }
                } finally { FreeConsole(); }
                Send(panel, 0, 0);
                Send(map, 0, 0);
            }
            return 0;
        } catch (Exception error) {
            File.WriteAllText("smoke-error.txt", error.GetType().Name + " " + error.Message);
            return 1;
        } finally {
            if (assigned) TerminateJobObject(job, 0);
            if (job != IntPtr.Zero) CloseHandle(job);
            if (hub != null) {
                if (!assigned && !hub.HasExited) hub.Kill();
                hub.WaitForExit(5000);
                hub.Dispose();
            }
        }
    }
}
'@
$work = Join-Path ([IO.Path]::GetTempPath()) ("SLEX test " + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $work | Out-Null
try {
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [IO.Compression.ZipFile]::ExtractToDirectory($zip, $work)
    # The publishing jobs include both archives. Stage the actual update on
    # Windows with the trusted checkout's client and compare it to the full ZIP.
    # A manual startup-only retest may have checked out just ci/.
    $clientSource = Join-Path (Split-Path $PSScriptRoot -Parent) 'Client\Update.ps1'
    if ($env:SLEX_TRACK -in @('official','experimental') -and (Test-Path -LiteralPath $clientSource)) {
        & {
            . $clientSource
            $full = Join-Path $work 'SLEX-Tiled'
            $bundle = Join-Path $full 'Games\original\SLEX'
            $payload = Join-Path $work 'update-test'
            $package = Join-Path (Split-Path $zip -Parent) 'SLEX-Game.zip'
            Confirm-Condition ((Get-Digest $clientSource) -ceq (Get-Digest (Join-Path $full 'Client\Update.ps1'))) 'Bundled client mismatch.'
            $key = Read-Small (Join-Path $bundle 'BuildId.txt') '' 64
            Confirm-Condition (Test-Id $key) 'Invalid bundled release ID.'
            $meta = [pscustomobject]@{
                track = $env:SLEX_TRACK
                bytes = [IO.FileInfo]::new($package).Length
                sha256 = Get-Digest $package
                revision = Read-Small (Join-Path $bundle 'Revision.txt') '' 64
            }
            Expand-Game $package $payload $key $meta
            $expanded = Join-Path $payload 'SLEX'
            $files = [IO.Directory]::GetFiles($expanded)
            Confirm-Condition ($files.Length -eq [IO.Directory]::GetFiles($bundle).Length) 'Update file count mismatch.'
            foreach ($item in $files) {
                $other = Join-Path $bundle ([IO.Path]::GetFileName($item))
                Confirm-Condition ((Get-Digest $item) -ceq (Get-Digest $other)) 'Update files differ from Windows release.'
            }
            Write-Output 'PASS real Windows update staging, source channel and parity with the full game.'
        }
    }
    $exe = Join-Path $work 'SlexSmoke.exe'
    Add-Type -TypeDefinition $probe -OutputAssembly $exe -OutputType WindowsApplication
    $test = Start-Process -FilePath $exe -WorkingDirectory $work -PassThru
    if (!$test.WaitForExit(100000)) {
        $test.Kill()
        throw 'Windows startup probe exceeded its timeout.'
    }
    if ($test.ExitCode -ne 0) {
        $log = Join-Path $work 'smoke-error.txt'
        if (Test-Path -LiteralPath $log) { throw [IO.File]::ReadAllText($log) }
        throw "Windows startup probe exited with code $($test.ExitCode)."
    }
    Write-Output 'PASS native Windows launcher, bundled channel, Play command, responsive tile window and hidden game console.'
} finally {
    for ($n = 0; $n -lt 10; $n++) {
        try { Remove-Item -LiteralPath $work -Recurse -Force; break }
        catch { if ($n -eq 9) { throw }; Start-Sleep -Milliseconds 300 }
    }
}
