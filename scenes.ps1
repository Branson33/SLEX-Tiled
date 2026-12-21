$ErrorActionPreference='Stop'
New-Item -ItemType Directory -Force shots | Out-Null
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;
using System.Threading;
public class Shot {
  [DllImport("user32.dll")] static extern IntPtr FindWindow(string c,string t);
  [DllImport("user32.dll")] static extern IntPtr GetDC(IntPtr h);
  [DllImport("user32.dll")] static extern bool PrintWindow(IntPtr win,IntPtr dc,uint mode);
  [DllImport("user32.dll")] static extern int ReleaseDC(IntPtr h,IntPtr dc);
  [DllImport("user32.dll")] static extern bool GetClientRect(IntPtr h,out Rectangle rect);
  [DllImport("gdi32.dll")] static extern bool BitBlt(IntPtr a,int x,int y,int w,int h,IntPtr b,int i,int j,int op);
  [DllImport("user32.dll")] static extern IntPtr SendMessage(IntPtr h,int msg,int key,int lp);
  static IntPtr win;
  public static void Open(string cls){
    for(int i=0;i<100;i++){
      win=FindWindow(cls,null);
      if(win!=IntPtr.Zero)return;
      Thread.Sleep(200);
    }
    throw new Exception("Window missing "+cls);
  }
  public static void Launcher(string name){
    Rectangle r;
    GetClientRect(win,out r);
    using(var b=new Bitmap(r.Width,r.Height,PixelFormat.Format24bppRgb)){
      using(var g=Graphics.FromImage(b)){
        var dest=g.GetHdc();var src=GetDC(win);
        BitBlt(dest,0,0,r.Width,r.Height,src,0,0,0xCC0020);
        ReleaseDC(win,src);g.ReleaseHdc(dest);
      }
      b.Save("shots/"+name+".png",ImageFormat.Png);
      using(var g=Graphics.FromImage(b)){
        var dest=g.GetHdc();PrintWindow(win,dest,1);g.ReleaseHdc(dest);
      }
      b.Save("shots/"+name+"-Print.png",ImageFormat.Png);
    }
  }
  public static void Key(int k){SendMessage(win,256,k,1);Thread.Sleep(120);}
  public static int Save(string dir,string name,int w,int h,bool click){
    if(name.StartsWith("Frame")){
       SendMessage(win,0x8020,100*(1+int.Parse(name.Substring(5))),0);
    }else {
       SendMessage(win,0x8020,0,0);
       Thread.Sleep(230);
    }
    int result=SendMessage(win,name.StartsWith("Hero")?0x801f:click?0x801e:0x801d,w,h).ToInt32();
    byte[] bytes=System.IO.File.ReadAllBytes(dir+"/capture.bin");
    if(bytes.Length!=4*w*h)throw new Exception("Bad frame size");
    using(var b=new Bitmap(w,h,PixelFormat.Format32bppRgb)){
      var data=b.LockBits(new Rectangle(0,0,w,h),ImageLockMode.WriteOnly,PixelFormat.Format32bppRgb);
      Marshal.Copy(bytes,0,data.Scan0,bytes.Length);
      b.UnlockBits(data);
      b.Save("shots/"+name+".png",ImageFormat.Png);
    }
    return result;
  }
}
'@
$env:SLEX_OFFLINE='1'
New-Item -ItemType Directory -Force hub/Games/original | Out-Null
Copy-Item game hub/Games/original/SLEX -Recurse
Set-Content -Encoding ASCII hub/Games/original/SLEX/Channel.txt stable
Set-Content -Encoding ASCII hub/Games/original/SLEX/Revision.txt $env:GITHUB_SHA
$hub=Start-Process '.\hub\SLEX Tiled.exe' -WorkingDirectory 'hub' -PassThru
try {
  [Shot]::Open("SlexTiledLauncher13")
  Start-Sleep -Milliseconds 1800
  [Shot]::Launcher("Launcher")
  Start-Sleep -Milliseconds 900
  [Shot]::Launcher("Launcher2")
} finally { if(!$hub.HasExited){$hub.Kill()} }
$inspected=0
foreach ($d in @(16,24,18,11,14,20,26,9,1)) {
  $env:PHOTO_LEVEL="$d"
  $dir="room$d"
  Copy-Item game $dir -Recurse
  New-Item -ItemType Directory -Force "$dir/save" | Out-Null
  $p=Start-Process ".\$dir\SLEX Tiled.exe" -WorkingDirectory $dir -ArgumentList "-u Freya -p Valkyrie -r human -g female -a neutral" -PassThru
  try {
    [Shot]::Open("SlexTiled10")
    Start-Sleep -Milliseconds 1000
    for ($i=0; $i -lt 60 -and !(Test-Path "$dir/photo.txt") -and !$p.HasExited; $i++) { [Shot]::Key(32) }
    if (Test-Path "$dir/photo.txt") {Get-Content "$dir/photo.txt"} else {Write-Warning "Blocked $d"; continue}
    if ($d -eq 1) {
      Start-Sleep -Milliseconds 600
      [void][Shot]::Save($dir,"Opening",1280,960,$false)
      [Shot]::Key(115)
      [void][Shot]::Save($dir,"FirstRoom",1280,960,$false)
      [Shot]::Key(73)
      [void][Shot]::Save($dir,"FirstInventory",1280,960,$false)
      [Shot]::Key(27)
      continue
    }
    [void][Shot]::Save($dir,"Floor$d",1920,1080,$false)
    [Shot]::Key(115)
    [void][Shot]::Save($dir,"Detail$d",1920,1080,$false)
    $hit=[Shot]::Save($dir,"Inspect$d",1920,1080,$true)
    Write-Output "Creature row at $d returned $hit"
    if ($hit) {
      $inspected++
      [void][Shot]::Save($dir,"Inspect4x3-$d",1280,960,$false)
      [Shot]::Key(27)
    }
    [void][Shot]::Save($dir,"Classic$d",1280,960,$false)
    if ($d -in @(16,24,18)) {
      [void][Shot]::Save($dir,"Small$d",720,500,$false)
      if ($d -eq 18) {
        for($j=0;$j -lt 48;$j++){
          [void][Shot]::Save($dir,("Frame{0:D2}" -f $j),800,560,$false)
        }
      }
      [void][Shot]::Save($dir,"Hero$d",1280,960,$false)
      [Shot]::Key(27)
      [Shot]::Key(113)
      [void][Shot]::Save($dir,"Controls$d",1280,960,$false)
      [Shot]::Key(27)
      [Shot]::Key(73)
      [void][Shot]::Save($dir,"Inventory$d",1280,960,$false)
      [Shot]::Key(27)
    }
    if ($p.HasExited) {throw 'Game unexpectedly closed'}
  } finally {
    Get-Process SLEX -ErrorAction SilentlyContinue | Stop-Process -Force
    Start-Sleep -Milliseconds 400
  }
}
if (!$inspected) {throw 'None of the tested creature row clicks registered.'}
Write-Output "PASS $inspected creature selections"

