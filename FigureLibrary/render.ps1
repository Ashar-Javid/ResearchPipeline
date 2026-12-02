<#
.SYNOPSIS
  Render one Blender build script headless, following the local CPU rule (3 threads, BelowNormal).
.EXAMPLE
  S:\Research\FigureLibrary\render.ps1 templates\tpl_3d_isometric.py
  S:\Research\FigureLibrary\render.ps1 A:\...\build_fig1_system.py -Final
#>
param(
  [Parameter(Mandatory = $true)][string]$Script,
  [switch]$Final,
  [int]$Threads = 3,
  [string]$Blender = "S:\Programs\blender.exe"
)
$load = [math]::Round((Get-Counter '\Processor(_Total)\% Processor Time' -SampleInterval 1 -MaxSamples 3).CounterSamples.CookedValue | Measure-Object -Average | Select-Object -ExpandProperty Average)
Write-Host "Machine CPU load before render: $load %"
if ($load -gt 55) { Write-Warning "CPU above 55 %: rendering with 2 threads"; $Threads = 2 }
$argList = @("-b", "-t", "$Threads", "--python", (Resolve-Path $Script).Path)
if ($Final) { $argList += @("--", "--final") }
$log = Join-Path $env:TEMP ("blender_" + [IO.Path]::GetFileNameWithoutExtension($Script) + ".log")
$p = Start-Process -FilePath $Blender -ArgumentList $argList -NoNewWindow -PassThru -RedirectStandardOutput $log
try { $p.PriorityClass = "BelowNormal" } catch {}
$p.WaitForExit()
Select-String -Path $log -Pattern "WROTE|Traceback|Error" | ForEach-Object { $_.Line }
Write-Host "Exit $($p.ExitCode); log: $log"
