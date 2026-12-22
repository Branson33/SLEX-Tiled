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
    const string LauncherClass = "SlexTiledLauncher13";
    const string LauncherTitle = "SLEX Tiled 1.5.0";
    const string GameTitle = "__GAME_TITLE__";
    const int Play = 101, Update = 102, Channel = 103, Log = 110;
    const uint Command = 0x0111;
    delegate bool Enumerate(IntPtr hwnd, IntPtr param);
    [DllImport("user32.dll")] static extern bool EnumWindows(Enumerate proc, IntPtr param);
    [DllImport("user32.dll")] static extern IntPtr GetDlgItem(IntPtr parent, int child);
    [DllImport("user32.dll")] static extern IntPtr GetWindow(IntPtr hwnd, uint command);
    [DllImport("user32.dll")] static extern bool IsWindowEnabled(IntPtr hwnd);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern bool PostMessage(IntPtr hwnd, uint message, IntPtr wp, IntPtr lp);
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
    [DllImport("user32.dll", EntryPoint="GetWindowLongW")] static extern int WindowStyle(IntPtr hwnd, int index);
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
        var title = cls == LauncherClass ? LauncherTitle : GameTitle;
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
                if (text.ToString() != title) return true;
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
        Require(SendMessageTimeout(hwnd, message, new IntPtr(command), IntPtr.Zero, 2, 10000, out result) != IntPtr.Zero,
                "Timed out waiting for SLEX command " + command);
    }
    static string ReadControl(IntPtr panel, int id) {
        var text = new StringBuilder(2048);
        IntPtr result;
        Require(ReadText(GetDlgItem(panel, id), 13, new IntPtr(text.Capacity), text, 2, 2000, out result) != IntPtr.Zero,
                "No reply from launcher control " + id);
        return text.ToString();
    }
    static void ExpectChannel(IntPtr panel, string path, string expected, bool saved) {
        string caption = ReadControl(panel, Channel);
        Require(caption == (expected == "stable" ? "Channel: Stable" : "Channel: Experimental"),
                "Expected " + expected + " channel. Got " + caption + ". " + ReadControl(panel, Log));
        if (saved) {
            Require(File.Exists(path) && File.ReadAllText(path).TrimEnd('\r','\n') == expected,
                    "The channel preference was not saved correctly.");
        } else Require(!File.Exists(path), "An implicit channel was written before confirmation.");
    }
    static void ConfirmExperimental(Process hub, IntPtr panel, bool accept) {
        // Post the initial command because the modal question suspends its caller.
        Require(PostMessage(panel, Command, new IntPtr(Channel), IntPtr.Zero), "Could not request Experimental.");
        var watch = Stopwatch.StartNew();
        IntPtr dialog = IntPtr.Zero;
        while (dialog == IntPtr.Zero && watch.ElapsedMilliseconds < 10000) {
            Require(!hub.HasExited, "Launcher closed during a channel change.");
            EnumWindows(delegate(IntPtr w, IntPtr ignored) {
                int id;
                GetWindowThreadProcessId(w, out id);
                if (id != hub.Id || GetWindow(w, 4) != panel || !IsWindowVisible(w)) return true;
                var cls = new StringBuilder(80);
                GetClassName(w, cls, cls.Capacity);
                if (cls.ToString() != "#32770") return true;
                dialog = w;
                return false;
            }, IntPtr.Zero);
            if (dialog == IntPtr.Zero) Thread.Sleep(40);
        }
        Require(dialog != IntPtr.Zero, "Experimental confirmation did not open.");
        var question = DialogText(dialog);
        Require(question.Contains("Switch to Experimental"), "Unexpected dialog: " + question);
        int answer = accept ? 6 : 7; // IDYES / IDNO
        var button = GetDlgItem(dialog, answer);
        Require(button != IntPtr.Zero && PostMessage(dialog, Command, new IntPtr(answer), button),
                "Could not answer the channel confirmation.");
        watch.Restart();
        while ((IsWindowVisible(dialog) || !IsWindowEnabled(panel)) && watch.ElapsedMilliseconds < 10000) Thread.Sleep(40);
        Require(!IsWindowVisible(dialog) && IsWindowEnabled(panel), "Confirmation did not close.");
        Send(panel, 0, 0); // Wait for the launcher to finish handling the command.
    }
    static void ExerciseChannels(Process hub, IntPtr panel, string root, string initial) {
        string state = Path.Combine(root, "Releases");
        string channel = Path.Combine(state, "CHANNEL");
        string current = Path.Combine(state, "CURRENT");
        ExpectChannel(panel, channel, initial, false);
        // Simulate a temporarily unavailable client. Local preferences must
        // remain usable without launching a helper or making any requests.
        var helper = Path.Combine(root, @"Client\Update.exe");
        File.Move(helper, helper + ".test");
        try {
            if (initial == "experimental") Send(panel, Command, Channel);
            ExpectChannel(panel, channel, "stable", initial == "experimental");
            ConfirmExperimental(hub, panel, false);
            ExpectChannel(panel, channel, "stable", initial == "experimental");
            ConfirmExperimental(hub, panel, true);
            ExpectChannel(panel, channel, "experimental", true);
            using (var held = File.Open(Path.Combine(state, "update.lock"), FileMode.OpenOrCreate, FileAccess.Write, FileShare.None)) {
                Send(panel, Command, Channel);
                ExpectChannel(panel, channel, "experimental", true);
            }
            Send(panel, Command, Channel);
            ExpectChannel(panel, channel, "stable", true);
            if (initial == "experimental") ConfirmExperimental(hub, panel, true);
            ExpectChannel(panel, channel, initial, true);
            Require(!File.Exists(current), "Channel selection alone changed the active build.");
        } finally { File.Move(helper + ".test", helper); }
    }
    static void LiveUpdate(IntPtr panel, string root, string channel) {
        string path = Path.Combine(root, "Update.log");
        if (File.Exists(path)) File.Delete(path);
        Send(panel, Command, Update);
        var watch = Stopwatch.StartNew();
        while (!IsWindowEnabled(GetDlgItem(panel, Update)) && watch.ElapsedMilliseconds < 75000) Thread.Sleep(100);
        Require(IsWindowEnabled(GetDlgItem(panel, Update)), "Update timed out. " + ReadControl(panel, Log));
        Require(File.Exists(path), "Update did not create a log.");
        var output = File.ReadAllText(path);
        string expected = "Already up to date on " + channel + ".";
        Require(output.Contains(expected) && ReadControl(panel, Log).Contains(expected),
                "The native client or the launcher log did not confirm the published build. " + output);
        Require(!File.Exists(Path.Combine(root, @"Releases\CURRENT")), "Same-version update switched the active game.");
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
            if (Environment.GetEnvironmentVariable("SLEX_LIVE_TEST") != "1") Environment.SetEnvironmentVariable("SLEX_OFFLINE","1");
            hub = Process.Start(new ProcessStartInfo(launcher) { UseShellExecute = false });
            assigned = AssignProcessToJobObject(job, hub.Handle);
            Require(assigned, "Could not isolate the test processes.");
            int id;
            var panel = WaitFor(job, hub, LauncherClass, launcher, out id);
            Require(id == hub.Id, "Unexpected launcher.");
            var channel = File.ReadAllText(Path.Combine(root, @"Games\original\SLEX\Channel.txt")).TrimEnd('\r','\n');
            Require(channel == "stable" || channel == "experimental", "Missing launch channel.");
            var startup = Stopwatch.StartNew();
            var startupPath = Path.Combine(root, "Update.log");
            while (startup.ElapsedMilliseconds < 90000) {
                Require(!hub.HasExited, "Launcher exited during startup.");
                if (File.Exists(startupPath) && new FileInfo(startupPath).Length > 0 && IsWindowEnabled(GetDlgItem(panel, Update))) break;
                Thread.Sleep(100);
            }
            Require(File.Exists(startupPath), "Startup log missing. " + ReadControl(panel, Log));
            Require(IsWindowEnabled(GetDlgItem(panel, Update)), "Startup check timed out.");
            var startupLog = File.ReadAllText(Path.Combine(root, "Update.log"));
            Require(startupLog.Contains("Checking launcher updates") || startupLog.Contains("Offline mode."), "Automatic launcher check missing. " + startupLog);
            if (Environment.GetEnvironmentVariable("SLEX_LIVE_TEST") == "1")
                Require(startupLog.Contains("Already up to date on " + channel + "."), "Startup game check failed. " + startupLog);
            ExerciseChannels(hub, panel, root, channel);
            if (Environment.GetEnvironmentVariable("SLEX_LIVE_TEST") == "1") LiveUpdate(panel, root, channel);
            Send(panel, Command, Play);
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
                // Exercise the real message loop without advancing the game.
                const uint KeyDown = 0x100;
                const int Caption = 0x00C00000;
                Require((WindowStyle(map, -16) & Caption) == Caption, "Expected windowed renderer.");
                Send(map, KeyDown, 0x71); // F2 help
                Send(map, KeyDown, 0x7A); // F11 while help is open
                Require((WindowStyle(map, -16) & Caption) == 0, "Fullscreen failed.");
                Send(map, KeyDown, 27);
                Send(map, KeyDown, 0x7A);
                Require((WindowStyle(map, -16) & Caption) == Caption, "Window restoration failed.");
                foreach (int key in new int[] {0x72, 0x73, 0x74}) Send(map, KeyDown, key);
                Send(map, 0, 0);
                Require(!game.HasExited && IsWindowVisible(map), "Renderer closed during control checks.");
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
    $full = Join-Path $work 'SLEX-Tiled'
    $launcher = Join-Path $full 'SLEX Tiled.exe'
    $client = Join-Path $full 'Client\Update.exe'
    if ([IO.Directory]::GetFiles($full, '*.ps1', [IO.SearchOption]::AllDirectories).Length) {
        throw 'The Windows player package must not ship PowerShell scripts.'
    }
    $digest = (Get-FileHash -LiteralPath $client -Algorithm SHA256).Hash.ToLowerInvariant()
    if (![Text.Encoding]::ASCII.GetString([IO.File]::ReadAllBytes($launcher)).Contains($digest)) {
        throw 'The launcher does not pin the bundled native updater.'
    }
    # Simulate the Internet-zone marking on both extracted executables.
    # The test only writes metadata to this job's disposable NTFS folder.
    foreach ($file in @($launcher, $client)) {
        Set-Content -LiteralPath $file -Stream Zone.Identifier -Value @('[ZoneTransfer]', 'ZoneId=3') -Encoding Ascii
        if ((Get-Content -LiteralPath $file -Stream Zone.Identifier) -notcontains 'ZoneId=3') {
            throw 'Could not simulate Internet-zone marking.'
        }
    }
    $bundle = Join-Path $full 'Games\original\SLEX'
    $track = [IO.File]::ReadAllText((Join-Path $bundle 'Channel.txt')).Trim()
    if (($env:SLEX_TRACK -eq 'official' -and $track -cne 'stable') -or
        ($env:SLEX_TRACK -eq 'experimental' -and $track -cne 'experimental')) {
        throw 'Wrong initial channel for this job.'
    }
    $package = Join-Path (Split-Path $zip -Parent) 'SLEX-Game.zip'
    if (Test-Path -LiteralPath $package) {
        $payload = Join-Path $work 'update-test'
        [IO.Compression.ZipFile]::ExtractToDirectory($package, $payload)
        $expanded = Join-Path $payload 'SLEX'
        $files = [IO.Directory]::GetFiles($expanded)
        if ($files.Length -ne [IO.Directory]::GetFiles($bundle).Length) { throw 'Update file count mismatch.' }
        foreach ($item in $files) {
            $other = Join-Path $bundle ([IO.Path]::GetFileName($item))
            if ((Get-FileHash -LiteralPath $item).Hash -cne (Get-FileHash -LiteralPath $other).Hash) {
                throw "Update payload differs from the full game at $other."
            }
        }
        Write-Output 'PASS Windows update payload and installed game parity.'
    }
    $exe = Join-Path $work 'SlexSmoke.exe'
    # The standalone 1.5.0 launcher archive packages its pinned 1.5 game.
    $gameTitle = if ([IO.Path]::GetFileName($zip) -eq 'SLEX-Tiled-1.5.0-Stable-Windows-x64.zip') {
        'SLEX Tiled 1.5'
    } else { 'SLEX Tiled 1.6' }
    if ([IO.File]::ReadAllLines((Join-Path $bundle 'Release.txt'))[0] -cne $gameTitle) {
        throw 'Unexpected renderer version in the game package.'
    }
    $probe = $probe.Replace('__GAME_TITLE__', $gameTitle)
    Add-Type -TypeDefinition $probe -OutputAssembly $exe -OutputType WindowsApplication
    $test = Start-Process -FilePath $exe -WorkingDirectory $work -PassThru
    if (!$test.WaitForExit(185000)) {
        $test.Kill()
        throw 'Windows startup probe exceeded its timeout.'
    }
    if ($test.ExitCode -ne 0) {
        $log = Join-Path $work 'smoke-error.txt'
        if (Test-Path -LiteralPath $log) { throw [IO.File]::ReadAllText($log) }
        throw "Windows startup probe exited with code $($test.ExitCode)."
    }
    Write-Output "PASS native launcher ($track), Internet-zone marking, offline channel cancel/accept, lock contention, persisted switch and return, Play, responsive tile window and hidden game console."
    if ($env:SLEX_LIVE_TEST -eq '1') {
        Write-Output "PASS real launcher Update button and live catalog check ($track)."
    }
} finally {
    for ($n = 0; $n -lt 10; $n++) {
        try { Remove-Item -LiteralPath $work -Recurse -Force; break }
        catch { if ($n -eq 9) { throw }; Start-Sleep -Milliseconds 300 }
    }
}

