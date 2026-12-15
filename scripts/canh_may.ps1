# Chi dieu khien dung tien trinh doc_giong_nhe.py: tam dung / chay tiep theo nhip
# Chay sau khi doc_giong_nhe.py da khoi dong: pwsh -NoProfile -File scripts/canh_may.ps1 (ghi canh.log o thu muc dang dung)
Add-Type -Namespace W -Name N -MemberDefinition '[DllImport("ntdll.dll")] public static extern int NtSuspendProcess(IntPtr h); [DllImport("ntdll.dll")] public static extern int NtResumeProcess(IntPtr h);'
Add-Type -AssemblyName System.Windows.Forms
function Ghi($s){ Add-Content -Path canh.log -Value ("{0:HH:mm:ss} {1}" -f (Get-Date),$s) -Encoding utf8 }
$id=(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object CommandLine -match ' doc_giong_nhe\.py ').ProcessId | Select-Object -First 1
if(-not $id){ Ghi 'khong thay doc_giong_nhe.py'; exit 1 }
$p=Get-Process -Id $id; $h=$p.Handle; [void][W.N]::NtResumeProcess($h); Ghi "bat dau pid $id"
$muc=@(@(20,40),@(30,15),@(30,10),@(60,5)); $m=1; $tot=0; $dung=$false
try{
 while(-not $p.HasExited){
  $p.Refresh(); $c0=$p.TotalProcessorTime.TotalSeconds
  Start-Sleep ($muc[$m][0]-4); if($p.HasExited){break}
  $td=$null;$cpu=$null
  try{ $c=(Get-Counter '\Processor Information(_Total)\% Processor Performance','\Processor Information(_Total)\% Processor Time' -SampleInterval 3 -ErrorAction Stop).CounterSamples; $td=[int]$c[0].CookedValue; $cpu=[int]$c[1].CookedValue }catch{}
  $ram=[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)
  $sac=[System.Windows.Forms.SystemInformation]::PowerStatus.PowerLineStatus -eq 'Online'
  $p.Refresh(); if($p.HasExited){break}; $ban=($p.TotalProcessorTime.TotalSeconds-$c0)/$muc[$m][0]
  if($ban -lt 0.5 -and $sac -and $ram -ge 0.8){ Ghi "bo doc dang nghi, giu muc=$m"; continue }
  if($null -eq $td -or ($td -lt 100 -and $cpu -gt 10) -or $cpu -gt 80 -or $ram -lt 0.8 -or -not $sac){ $m=[math]::Max(0,$m-1); $tot=0 }
  else{ $tot++; if($tot -ge 2 -and $m -lt 1){ $m++; $tot=0 } }
  Ghi "toc_do=$td cpu=$cpu ram=$ram sac=$sac muc=$m"
  [void][W.N]::NtSuspendProcess($h); $dung=$true
  Start-Sleep $muc[$m][1]
  while(($s=[System.Windows.Forms.SystemInformation]::PowerStatus).PowerLineStatus -ne 'Online' -and $s.BatteryLifePercent -lt 0.25){ Ghi 'pin yeu, cho cam sac'; Start-Sleep 30 }
  [void][W.N]::NtResumeProcess($h); $dung=$false
 }
}finally{ if($dung -and -not $p.HasExited){ [void][W.N]::NtResumeProcess($h) }; Ghi 'ket thuc' }

