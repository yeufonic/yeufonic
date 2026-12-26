# Yeufonic for Windows: bespoke WPF installer wizard.
# Launched hidden by the NSIS self-extracting bootstrapper so there is no cramped
# NSIS dialog and no separate PowerShell console window during setup.ps1.
param(
    [Parameter(Mandatory = $true)][string]$PayloadDir,
    [Parameter(Mandatory = $true)][string]$Version,
    [string]$AppName = 'Yeufonic',
    [string]$RegName = 'Yeufonic',
    [string]$LegacyAppName = 'YuE2 Studio',
    [string]$LegacyRegName = 'YuE2Studio',
    [string]$DefaultInstallDir = '',
    [string]$SetupArgs = '',
    [string]$TestManifest = '',
    [switch]$TestSmall,
    [switch]$TestCpp,
    [switch]$TestCppFull
)

Add-Type -AssemblyName PresentationFramework
Add-Type -AssemblyName PresentationCore
Add-Type -AssemblyName WindowsBase
Add-Type -AssemblyName System.Windows.Forms

# setup.ps1 runs as a child with no window; its output is read a line at a time on the UI's timer
# (ReadLineAsync, polled), so no other thread ever touches the window.
function Start-SetupRunner([string]$FileName, [string]$Arguments) {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $FileName
    $psi.Arguments = $Arguments
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.EnvironmentVariables['YEUFONIC_INSTALLER_UI'] = '1'
    $proc = [System.Diagnostics.Process]::Start($psi)
    return [pscustomobject]@{
        Proc    = $proc
        Out     = $proc.StandardOutput.ReadLineAsync()
        Err     = $proc.StandardError.ReadLineAsync()
        OutDone = $false
        ErrDone = $false
    }
}

# Up to $Max lines that have arrived since the last call, from either stream.
function Read-SetupLines($Runner, [int]$Max) {
    $lines = New-Object System.Collections.Generic.List[string]
    $more = $true
    while ($more -and $lines.Count -lt $Max) {
        $more = $false
        if (-not $Runner.OutDone -and $Runner.Out.IsCompleted) {
            $more = $true
            $l = $Runner.Out.Result
            if ($null -eq $l) { $Runner.OutDone = $true } else { $lines.Add($l); $Runner.Out = $Runner.Proc.StandardOutput.ReadLineAsync() }
        }
        if (-not $Runner.ErrDone -and $Runner.Err.IsCompleted) {
            $more = $true
            $l = $Runner.Err.Result
            if ($null -eq $l) { $Runner.ErrDone = $true } else { $lines.Add($l); $Runner.Err = $Runner.Proc.StandardError.ReadLineAsync() }
        }
    }
    return ,$lines
}

function Test-SetupFinished($Runner) {
    return ($Runner.OutDone -and $Runner.ErrDone -and $Runner.Proc.HasExited)
}

# Stops setup and everything it started (downloads, pip, the engine's first run).
function Stop-SetupRunner($Runner) {
    try {
        if (-not $Runner.Proc.HasExited) {
            try { & "$env:WINDIR\System32\taskkill.exe" /T /F /PID $Runner.Proc.Id 2>&1 | Out-Null } catch {}
            if (-not $Runner.Proc.HasExited) { $Runner.Proc.Kill() }
        }
    } catch {}
}

$ErrorActionPreference = 'Stop'

# ------------------------------------------------------------------- helpers & detection
function Get-RegValue([string]$Path, [string]$Name, $Default = $null) {
    try {
        $item = Get-ItemProperty -Path $Path -Name $Name -ErrorAction Stop
        return $item.$Name
    } catch {
        return $Default
    }
}

function Set-RegStr([string]$Path, [string]$Name, [string]$Value) {
    if (-not (Test-Path $Path)) { New-Item -Path $Path -Force | Out-Null }
    Set-ItemProperty -Path $Path -Name $Name -Value $Value -Type String | Out-Null
}

function Set-RegDword([string]$Path, [string]$Name, [int]$Value) {
    if (-not (Test-Path $Path)) { New-Item -Path $Path -Force | Out-Null }
    Set-ItemProperty -Path $Path -Name $Name -Value $Value -Type DWord | Out-Null
}

function Get-IniValue([string]$Path, [string]$Key) {
    if (-not (Test-Path $Path)) { return '' }
    $m = Get-Content $Path -ErrorAction SilentlyContinue | Where-Object { $_ -match "^\s*$Key\s*=\s*(.*)$" } | Select-Object -First 1
    if ($m -and $m -match "^\s*$Key\s*=\s*(.*)$") { return $Matches[1].Trim() }
    return ''
}

function Detect-Gpu {
    $result = @{ Name = ''; VramGB = 0.0; Found = $false }
    try {
        $nvsmi = Get-Command 'nvidia-smi.exe' -ErrorAction SilentlyContinue
        if (-not $nvsmi) {
            $sysNvsmi = Join-Path $env:WINDIR 'System32\nvidia-smi.exe'
            if (Test-Path $sysNvsmi) { $nvsmi = @{ Source = $sysNvsmi } }
        }
        if ($nvsmi) {
            $psi = New-Object System.Diagnostics.ProcessStartInfo
            $psi.FileName = $nvsmi.Source
            $psi.Arguments = '--query-gpu=name,memory.total --format=csv,noheader,nounits'
            $psi.UseShellExecute = $false
            $psi.RedirectStandardOutput = $true
            $psi.CreateNoWindow = $true
            $p = [System.Diagnostics.Process]::Start($psi)
            $out = $p.StandardOutput.ReadToEnd()
            $p.WaitForExit(4000) | Out-Null
            $first = ($out -split "`r?`n" | Where-Object { $_.Trim() } | Select-Object -First 1)
            if ($first -and $first -match '^([^,]+),\s*(\d+)') {
                $result.Name = $Matches[1].Trim()
                $result.VramGB = [math]::Round(([double]$Matches[2]) / 1024.0, 1)
                $result.Found = $true
                return $result
            }
        }
    } catch {}
    try {
        $gpus = Get-CimInstance Win32_VideoController -ErrorAction SilentlyContinue | Where-Object { $_.Name -match 'NVIDIA' } | Select-Object -First 1
        if ($gpus) {
            $result.Name = $gpus.Name
            if ($gpus.AdapterRAM -gt 0) {
                $result.VramGB = [math]::Round(([double]$gpus.AdapterRAM) / 1GB, 1)
            }
            $result.Found = $true
        }
    } catch {}
    return $result
}

function Format-GB([double]$gb) {
    if ($gb -le 0.05) { return '0 GB' }
    if ($gb -lt 1.0) { return ('{0:N0} MB' -f ($gb * 1024)) }
    return ('{0:N1} GB' -f $gb)
}

function Get-RunningYeufonic([string]$Dir) {
    try {
        $target = Join-Path $Dir 'Yeufonic.exe'
        return @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object { $_.ExecutablePath -and $_.ExecutablePath -ieq $target }).Count
    } catch {
        return 0
    }
}

# ------------------------------------------------------------------- detect install state
if (-not $DefaultInstallDir) {
    $DefaultInstallDir = Join-Path $env:LOCALAPPDATA "Programs\$RegName"
}
$RegSoft       = "HKCU:\Software\$RegName"
$RegUninst     = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\$RegName"
$LegacyRegSoft = "HKCU:\Software\$LegacyRegName"
$LegacyRegUn   = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\$LegacyRegName"

$Updating   = $false
$Legacy     = $false
$OldVersion = ''
$InstallDir = $DefaultInstallDir
$PrevReg    = $RegSoft

$savedDir = Get-RegValue $RegSoft 'InstallDir' ''
$savedVer = Get-RegValue $RegUninst 'DisplayVersion' ''
if (-not $savedDir) {
    $legDir = Get-RegValue $LegacyRegSoft 'InstallDir' ''
    if ($legDir -and (Test-Path (Join-Path $legDir 'launcher.py'))) {
        $Legacy   = $true
        $savedDir = $legDir
        $PrevReg  = $LegacyRegSoft
        $savedVer = Get-RegValue $LegacyRegUn 'DisplayVersion' '?'
    }
}
if ($savedVer -and $savedDir -and (Test-Path (Join-Path $savedDir 'launcher.py'))) {
    $Updating   = $true
    $InstallDir = $savedDir
    $OldVersion = $savedVer
    $verFile = Join-Path $InstallDir 'studio\VERSION'
    if (Test-Path $verFile) {
        $v = (Get-Content $verFile -ErrorAction SilentlyContinue | Select-Object -First 1)
        if ($v -and $v.Trim()) { $OldVersion = $v.Trim() }
    }
}

$Gpu = Detect-Gpu

# Recommend engine + model tier from detected VRAM
$RecEngine = 'comfyui'
$RecTier   = 'bf16'
if ($Gpu.Found -and $Gpu.VramGB -gt 0) {
    if ($Gpu.VramGB -le 5.5)      { $RecEngine = 'yue2cpp'; $RecTier = 'q5' }
    elseif ($Gpu.VramGB -le 7.5)  { $RecEngine = 'yue2cpp'; $RecTier = 'q6' }
    elseif ($Gpu.VramGB -le 11.5) { $RecEngine = 'yue2cpp'; $RecTier = 'q8' }
    else                          { $RecEngine = 'comfyui'; $RecTier = 'bf16' }
}

# Initial selections (preserve previous choices on update, else hardware recommendation)
$InitEngine = if ($Updating) {
    $e = Get-RegValue $PrevReg 'Engine' ''
    if (-not $e) { $e = Get-IniValue (Join-Path $InstallDir 'settings.ini') 'engine' }
    if ($e -eq 'yue2cpp') { 'yue2cpp' } else { 'comfyui' }
} else { $RecEngine }
if ($TestCpp) { $InitEngine = 'yue2cpp' }

$InitComfyTier = if ($Updating) {
    $lv = [int](Get-RegValue $PrevReg 'LowVram' 0)
    $sm = [int](Get-RegValue $PrevReg 'SmallModel' 0)
    if ($lv -eq 1) { 'lowvram' }
    elseif ($sm -eq 1 -or (-not (Test-Path (Join-Path $InstallDir 'engine\ComfyUI\models\checkpoints\yue2_3b_bf16.safetensors')) -and (Test-Path (Join-Path $InstallDir 'engine\ComfyUI\models\checkpoints\yue2_3b_int8_convrot.safetensors')))) { 'int8' }
    else { 'bf16' }
} else {
    if ($Gpu.Found -and $Gpu.VramGB -gt 0 -and $Gpu.VramGB -le 7.5) { 'lowvram' }
    elseif ($Gpu.Found -and $Gpu.VramGB -gt 0 -and $Gpu.VramGB -le 11.5) { 'int8' }
    else { 'bf16' }
}
if ($TestSmall) { $InitComfyTier = 'int8' }

$InitCppTier = if ($Updating) {
    $lv = [int](Get-RegValue $PrevReg 'LowVram' 0)
    $cf = [int](Get-RegValue $PrevReg 'CppFullModel' 0)
    $iniModel = Get-IniValue (Join-Path $InstallDir 'settings.ini') 'yue2cpp_model'
    if ($lv -eq 1 -or $iniModel -eq 'YuE2-3B-Q5_K_M.gguf') { 'q5' }
    elseif ($iniModel -eq 'YuE2-3B-Q6_K.gguf') { 'q6' }
    elseif ($cf -eq 1 -or $iniModel -eq 'YuE2-3B-BF16.gguf') { 'bf16' }
    else { 'q8' }
} else {
    if ($RecEngine -eq 'yue2cpp') { $RecTier } else { 'q8' }
}
if ($TestCppFull) { $InitCppTier = 'bf16' }

# Load terms.txt
$TermsPath = Join-Path $PayloadDir 'terms.txt'
$TermsContent = if (Test-Path $TermsPath) { Get-Content $TermsPath -Raw -Encoding UTF8 } else { 'Yeufonic licence terms.' }

# ------------------------------------------------------------------- XAML UI
[xml]$xaml = @"
<Window xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
        xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
        Title="$AppName Setup"
        Width="1200" Height="820"
        MinWidth="960" MinHeight="640"
        WindowStartupLocation="CenterScreen"
        WindowStyle="None"
        ResizeMode="CanResize"
        Background="#08080b"
        Foreground="#f4f4f7"
        FontFamily="Segoe UI, Arial"
        TextOptions.TextFormattingMode="Ideal"
        TextOptions.TextRenderingMode="ClearType"
        UseLayoutRounding="True"
        SnapsToDevicePixels="True">
  <WindowChrome.WindowChrome>
    <WindowChrome CaptionHeight="64" ResizeBorderThickness="6" CornerRadius="10" GlassFrameThickness="0"/>
  </WindowChrome.WindowChrome>
  <Window.Resources>
    <SolidColorBrush x:Key="BgBrush" Color="#08080b"/>
    <SolidColorBrush x:Key="PanelBrush" Color="#14141a"/>
    <SolidColorBrush x:Key="CardBrush" Color="#1a1a21"/>
    <SolidColorBrush x:Key="CardHoverBrush" Color="#22222c"/>
    <SolidColorBrush x:Key="BorderBrushSubtle" Color="#2a2a36"/>
    <SolidColorBrush x:Key="AccentPurple" Color="#7b5cff"/>
    <SolidColorBrush x:Key="AccentPink" Color="#ff4d94"/>
    <SolidColorBrush x:Key="GoodBrush" Color="#34d399"/>
    <SolidColorBrush x:Key="WarnBrush" Color="#fbbf24"/>
    <SolidColorBrush x:Key="BadBrush" Color="#f87171"/>
    <SolidColorBrush x:Key="TextBrush" Color="#f4f4f7"/>
    <SolidColorBrush x:Key="MutedBrush" Color="#9b9ba8"/>
    <LinearGradientBrush x:Key="AccentGradient" StartPoint="0,0" EndPoint="1,0">
      <GradientStop Color="#7b5cff" Offset="0"/>
      <GradientStop Color="#ff4d94" Offset="1"/>
    </LinearGradientBrush>

    <!-- Primary gradient button -->
    <Style x:Key="PrimaryBtn" TargetType="Button">
      <Setter Property="Foreground" Value="#ffffff"/>
      <Setter Property="FontSize" Value="13.5"/>
      <Setter Property="FontWeight" Value="SemiBold"/>
      <Setter Property="Padding" Value="22,9"/>
      <Setter Property="Cursor" Value="Hand"/>
      <Setter Property="BorderThickness" Value="0"/>
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="Button">
            <Border x:Name="bd" CornerRadius="8" Background="{StaticResource AccentGradient}" Padding="{TemplateBinding Padding}">
              <ContentPresenter HorizontalAlignment="Center" VerticalAlignment="Center"/>
            </Border>
            <ControlTemplate.Triggers>
              <Trigger Property="IsMouseOver" Value="True">
                <Setter TargetName="bd" Property="Opacity" Value="0.90"/>
              </Trigger>
              <Trigger Property="IsPressed" Value="True">
                <Setter TargetName="bd" Property="Opacity" Value="0.80"/>
              </Trigger>
              <Trigger Property="IsEnabled" Value="False">
                <Setter TargetName="bd" Property="Opacity" Value="0.35"/>
              </Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>

    <!-- Secondary dark button -->
    <Style x:Key="SecondaryBtn" TargetType="Button">
      <Setter Property="Foreground" Value="#f4f4f7"/>
      <Setter Property="FontSize" Value="13"/>
      <Setter Property="FontWeight" Value="Medium"/>
      <Setter Property="Padding" Value="16,8"/>
      <Setter Property="Cursor" Value="Hand"/>
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="Button">
            <Border x:Name="bd" CornerRadius="8" Background="#1a1a21" BorderBrush="#2e2e3d" BorderThickness="1" Padding="{TemplateBinding Padding}">
              <ContentPresenter HorizontalAlignment="Center" VerticalAlignment="Center"/>
            </Border>
            <ControlTemplate.Triggers>
              <Trigger Property="IsMouseOver" Value="True">
                <Setter TargetName="bd" Property="Background" Value="#252532"/>
                <Setter TargetName="bd" Property="BorderBrush" Value="#45455a"/>
              </Trigger>
              <Trigger Property="IsEnabled" Value="False">
                <Setter TargetName="bd" Property="Opacity" Value="0.35"/>
              </Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>

    <!-- Window chrome icon button -->
    <Style x:Key="ChromeBtn" TargetType="Button">
      <Setter Property="Width" Value="36"/>
      <Setter Property="Height" Value="32"/>
      <Setter Property="Foreground" Value="#9b9ba8"/>
      <Setter Property="Background" Value="Transparent"/>
      <Setter Property="BorderThickness" Value="0"/>
      <Setter Property="FontSize" Value="13"/>
      <Setter Property="Cursor" Value="Hand"/>
      <Setter Property="WindowChrome.IsHitTestVisibleInChrome" Value="True"/>
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="Button">
            <Border x:Name="bd" Background="{TemplateBinding Background}" CornerRadius="6">
              <ContentPresenter HorizontalAlignment="Center" VerticalAlignment="Center"/>
            </Border>
            <ControlTemplate.Triggers>
              <Trigger Property="IsMouseOver" Value="True">
                <Setter TargetName="bd" Property="Background" Value="#242430"/>
                <Setter Property="Foreground" Value="#ffffff"/>
              </Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>

    <!-- Selectable radio card -->
    <Style x:Key="CardRadio" TargetType="RadioButton">
      <Setter Property="Cursor" Value="Hand"/>
      <Setter Property="Foreground" Value="#f4f4f7"/>
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="RadioButton">
            <Border x:Name="bd" CornerRadius="10" Background="#1a1a21" BorderBrush="#2a2a36" BorderThickness="1.5" Padding="12,10">
              <Grid>
                <Grid.ColumnDefinitions>
                  <ColumnDefinition Width="Auto"/>
                  <ColumnDefinition Width="*"/>
                </Grid.ColumnDefinitions>
                <Grid Width="16" Height="16" Margin="0,2,10,0" VerticalAlignment="Top">
                  <Ellipse x:Name="ring" Stroke="#555568" StrokeThickness="1.5" Fill="Transparent"/>
                  <Ellipse x:Name="dot" Width="8" Height="8" Fill="#7b5cff" Visibility="Collapsed"/>
                </Grid>
                <ContentPresenter Grid.Column="1"/>
              </Grid>
            </Border>
            <ControlTemplate.Triggers>
              <Trigger Property="IsMouseOver" Value="True">
                <Setter TargetName="bd" Property="Background" Value="#20202a"/>
                <Setter TargetName="bd" Property="BorderBrush" Value="#44445a"/>
              </Trigger>
              <Trigger Property="IsChecked" Value="True">
                <Setter TargetName="bd" Property="Background" Value="#1e1b2e"/>
                <Setter TargetName="bd" Property="BorderBrush" Value="#7b5cff"/>
                <Setter TargetName="ring" Property="Stroke" Value="#7b5cff"/>
                <Setter TargetName="dot" Property="Visibility" Value="Visible"/>
              </Trigger>
              <Trigger Property="IsEnabled" Value="False">
                <Setter TargetName="bd" Property="Opacity" Value="0.4"/>
              </Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>

    <!-- Selectable addon checkbox card -->
    <Style x:Key="AddonCheck" TargetType="CheckBox">
      <Setter Property="Cursor" Value="Hand"/>
      <Setter Property="Foreground" Value="#f4f4f7"/>
      <Setter Property="Margin" Value="0,0,0,5"/>
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="CheckBox">
            <Border x:Name="bd" CornerRadius="9" Background="#1a1a21" BorderBrush="#2a2a36" BorderThickness="1.2" Padding="11,5.5">
              <Grid>
                <Grid.ColumnDefinitions>
                  <ColumnDefinition Width="Auto"/>
                  <ColumnDefinition Width="*"/>
                </Grid.ColumnDefinitions>
                <Border x:Name="box" Width="17" Height="17" CornerRadius="4" Margin="0,1,10,0" VerticalAlignment="Top"
                        Background="#101016" BorderBrush="#555568" BorderThickness="1.4">
                  <TextBlock x:Name="chk" Text="&#x2713;" FontSize="11.5" FontWeight="Bold" Foreground="#ffffff"
                             HorizontalAlignment="Center" VerticalAlignment="Center" Visibility="Collapsed"/>
                </Border>
                <ContentPresenter Grid.Column="1"/>
              </Grid>
            </Border>
            <ControlTemplate.Triggers>
              <Trigger Property="IsMouseOver" Value="True">
                <Setter TargetName="bd" Property="Background" Value="#20202a"/>
                <Setter TargetName="bd" Property="BorderBrush" Value="#44445a"/>
              </Trigger>
              <Trigger Property="IsChecked" Value="True">
                <Setter TargetName="bd" Property="Background" Value="#1b1929"/>
                <Setter TargetName="bd" Property="BorderBrush" Value="#634bd4"/>
                <Setter TargetName="box" Property="Background" Value="#7b5cff"/>
                <Setter TargetName="box" Property="BorderBrush" Value="#7b5cff"/>
                <Setter TargetName="chk" Property="Visibility" Value="Visible"/>
              </Trigger>
              <Trigger Property="IsEnabled" Value="False">
                <Setter TargetName="bd" Property="Opacity" Value="0.4"/>
              </Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>

    <!-- Simple inline checkbox -->
    <Style x:Key="InlineCheck" TargetType="CheckBox">
      <Setter Property="Cursor" Value="Hand"/>
      <Setter Property="Foreground" Value="#f4f4f7"/>
      <Setter Property="FontSize" Value="13"/>
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="CheckBox">
            <StackPanel Orientation="Horizontal" VerticalAlignment="Center">
              <Border x:Name="box" Width="18" Height="18" CornerRadius="4" Margin="0,0,9,0"
                      Background="#14141a" BorderBrush="#555568" BorderThickness="1.5">
                <TextBlock x:Name="chk" Text="&#x2713;" FontSize="12" FontWeight="Bold" Foreground="#ffffff"
                           HorizontalAlignment="Center" VerticalAlignment="Center" Visibility="Collapsed"/>
              </Border>
              <ContentPresenter VerticalAlignment="Center"/>
            </StackPanel>
            <ControlTemplate.Triggers>
              <Trigger Property="IsChecked" Value="True">
                <Setter TargetName="box" Property="Background" Value="#7b5cff"/>
                <Setter TargetName="box" Property="BorderBrush" Value="#7b5cff"/>
                <Setter TargetName="chk" Property="Visibility" Value="Visible"/>
              </Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>
  </Window.Resources>

  <!-- Outer border -->
  <Border BorderBrush="#262633" BorderThickness="1" Background="#08080b">
    <Grid>
      <Grid.LayoutTransform>
        <ScaleTransform x:Name="UiScale" ScaleX="1.22" ScaleY="1.22"/>
      </Grid.LayoutTransform>
      <Grid.RowDefinitions>
        <RowDefinition Height="52"/>
        <RowDefinition Height="*"/>
        <RowDefinition Height="64"/>
      </Grid.RowDefinitions>

      <!-- Top Header / Titlebar -->
      <Border Grid.Row="0" Background="#101016" BorderBrush="#20202b" BorderThickness="0,0,0,1" Padding="18,0,10,0">
        <Grid>
          <Grid.ColumnDefinitions>
            <ColumnDefinition Width="Auto"/>
            <ColumnDefinition Width="*"/>
            <ColumnDefinition Width="Auto"/>
          </Grid.ColumnDefinitions>

          <!-- Vector Yeufonic logo + brand -->
          <StackPanel Grid.Column="0" Orientation="Horizontal" VerticalAlignment="Center">
            <Viewbox Width="26" Height="28" Margin="0,0,10,0">
              <Canvas Width="48" Height="54">
                <Path Data="M24,49 V31 M24,31 C24,21 11,18 6,7 M24,31 C24,21 37,18 42,7"
                      StrokeThickness="8.5" StrokeStartLineCap="Round" StrokeEndLineCap="Round">
                  <Path.Stroke>
                    <LinearGradientBrush StartPoint="0,1" EndPoint="0,0">
                      <GradientStop Color="#7b5cff" Offset="0"/>
                      <GradientStop Color="#ff4d94" Offset="1"/>
                    </LinearGradientBrush>
                  </Path.Stroke>
                </Path>
                <Ellipse Canvas.Left="37" Canvas.Top="2" Width="10" Height="10" Fill="#a3e635"/>
              </Canvas>
            </Viewbox>
            <TextBlock Text="$AppName" FontSize="15.5" FontWeight="SemiBold" Foreground="#ffffff" VerticalAlignment="Center"/>
            <Border Background="#1f1f2b" CornerRadius="5" Padding="7,2" Margin="9,0,0,0" VerticalAlignment="Center">
              <TextBlock Text="v$Version" FontSize="11" Foreground="#9b9ba8"/>
            </Border>
          </StackPanel>

          <!-- Step indicator pills -->
          <StackPanel Grid.Column="1" Orientation="Horizontal" HorizontalAlignment="Center" VerticalAlignment="Center">
            <Border x:Name="Pill1" CornerRadius="12" Padding="11,4" Margin="3,0" Background="#221e38">
              <TextBlock x:Name="Pill1Text" Text="1. Welcome" FontSize="11.5" FontWeight="SemiBold" Foreground="#c4b5fd"/>
            </Border>
            <TextBlock Text="&#x203A;" Foreground="#444455" VerticalAlignment="Center" Margin="3,0"/>
            <Border x:Name="Pill2" CornerRadius="12" Padding="11,4" Margin="3,0" Background="Transparent">
              <TextBlock x:Name="Pill2Text" Text="2. Setup" FontSize="11.5" Foreground="#6e6e80"/>
            </Border>
            <TextBlock Text="&#x203A;" Foreground="#444455" VerticalAlignment="Center" Margin="3,0"/>
            <Border x:Name="Pill3" CornerRadius="12" Padding="11,4" Margin="3,0" Background="Transparent">
              <TextBlock x:Name="Pill3Text" Text="3. Install" FontSize="11.5" Foreground="#6e6e80"/>
            </Border>
            <TextBlock Text="&#x203A;" Foreground="#444455" VerticalAlignment="Center" Margin="3,0"/>
            <Border x:Name="Pill4" CornerRadius="12" Padding="11,4" Margin="3,0" Background="Transparent">
              <TextBlock x:Name="Pill4Text" Text="4. Done" FontSize="11.5" Foreground="#6e6e80"/>
            </Border>
          </StackPanel>

          <!-- Window controls -->
          <StackPanel Grid.Column="2" Orientation="Horizontal" VerticalAlignment="Center">
            <Button x:Name="BtnMin" Content="&#x2013;" Style="{StaticResource ChromeBtn}" ToolTip="Minimize"/>
            <Button x:Name="BtnClose" Content="&#x2715;" Style="{StaticResource ChromeBtn}" ToolTip="Close"/>
          </StackPanel>
        </Grid>
      </Border>

      <!-- Main Page Area -->
      <Grid Grid.Row="1" Margin="28,20,28,14">

        <!-- ==================== PAGE 1: WELCOME & TERMS ==================== -->
        <Grid x:Name="PageWelcome" Visibility="Visible">
          <Grid.RowDefinitions>
            <RowDefinition Height="Auto"/>
            <RowDefinition Height="Auto"/>
            <RowDefinition Height="*"/>
            <RowDefinition Height="Auto"/>
          </Grid.RowDefinitions>

          <!-- Hero banner -->
          <Grid Grid.Row="0" Margin="0,0,0,14">
            <Grid.ColumnDefinitions>
              <ColumnDefinition Width="Auto"/>
              <ColumnDefinition Width="*"/>
            </Grid.ColumnDefinitions>
            <Border Width="64" Height="64" CornerRadius="16" Margin="0,0,18,0" VerticalAlignment="Center">
              <Border.Background>
                <LinearGradientBrush StartPoint="0,0" EndPoint="1,1">
                  <GradientStop Color="#7b5cff" Offset="0"/>
                  <GradientStop Color="#ff4d94" Offset="1"/>
                </LinearGradientBrush>
              </Border.Background>
              <Viewbox Width="44" Height="44">
                <Canvas Width="64" Height="64">
                  <Path Data="M32,54 V36 M32,36 C32,26 20,23 15,12 M32,36 C32,26 44,23 49,12"
                        Stroke="#ffffff" StrokeThickness="7.5" StrokeStartLineCap="Round" StrokeEndLineCap="Round"/>
                  <Ellipse Canvas.Left="44.4" Canvas.Top="7.4" Width="9.2" Height="9.2" Fill="#a3e635"/>
                </Canvas>
              </Viewbox>
            </Border>
            <StackPanel Grid.Column="1" VerticalAlignment="Center">
              <TextBlock x:Name="WelcomeTitleText" Text="Install $AppName" FontSize="24" FontWeight="Bold" Foreground="#ffffff"/>
              <TextBlock x:Name="WelcomeSubText" Text="Write, plan and render songs locally on your PC with YuE2."
                         FontSize="13.5" Foreground="#9b9ba8" TextWrapping="Wrap" Margin="0,4,0,0"/>
            </StackPanel>
          </Grid>

          <!-- Detected GPU & Install Status banner -->
          <Border Grid.Row="1" Background="#14141a" BorderBrush="#262635" BorderThickness="1" CornerRadius="10" Padding="14,10" Margin="0,0,0,14">
            <Grid>
              <Grid.ColumnDefinitions>
                <ColumnDefinition Width="*"/>
                <ColumnDefinition Width="Auto"/>
              </Grid.ColumnDefinitions>
              <StackPanel Grid.Column="0">
                <TextBlock x:Name="GpuLineText" Text="Checking graphics card..." FontSize="13" FontWeight="SemiBold" Foreground="#f4f4f7"/>
                <TextBlock x:Name="GpuHintText" Text="" FontSize="12" Foreground="#9b9ba8" Margin="0,2,0,0" TextWrapping="Wrap"/>
              </StackPanel>
              <Border x:Name="GpuBadge" Grid.Column="1" Background="#132a22" BorderBrush="#1f513f" BorderThickness="1"
                      CornerRadius="6" Padding="10,4" VerticalAlignment="Center" Margin="12,0,0,0">
                <TextBlock x:Name="GpuBadgeText" Text="GPU Ready" FontSize="11.5" FontWeight="SemiBold" Foreground="#34d399"/>
              </Border>
            </Grid>
          </Border>

          <!-- Licence / Terms box -->
          <Border Grid.Row="2" Background="#101016" BorderBrush="#242432" BorderThickness="1" CornerRadius="10" Padding="12,10">
            <Grid>
              <Grid.RowDefinitions>
                <RowDefinition Height="Auto"/>
                <RowDefinition Height="*"/>
              </Grid.RowDefinitions>
              <TextBlock Grid.Row="0" Text="Licence &amp; Third-Party Terms (each component is used under its own terms)"
                         FontSize="11.5" FontWeight="SemiBold" Foreground="#9b9ba8" Margin="0,0,0,6"/>
              <TextBox x:Name="TermsBox" Grid.Row="1" IsReadOnly="True" TextWrapping="Wrap"
                       VerticalScrollBarVisibility="Auto" Background="Transparent" BorderThickness="0"
                       Foreground="#c6c6d4" FontFamily="Consolas, Segoe UI" FontSize="11.5"/>
            </Grid>
          </Border>

          <!-- Accept terms checkbox -->
          <CheckBox x:Name="ChkAcceptTerms" Grid.Row="3" Margin="2,12,0,0" Style="{StaticResource InlineCheck}"
                    Content="I accept the licence terms for Yeufonic and its included components"/>
        </Grid>

        <!-- ==================== PAGE 2: SETUP & COMPONENTS ==================== -->
        <Grid x:Name="PageSetup" Visibility="Collapsed">
          <Grid.ColumnDefinitions>
            <ColumnDefinition Width="1.05*"/>
            <ColumnDefinition Width="24"/>
            <ColumnDefinition Width="1.0*"/>
          </Grid.ColumnDefinitions>

          <!-- LEFT COLUMN: Engine + Model Tier + Install Folder -->
          <Grid Grid.Column="0">
            <Grid.RowDefinitions>
              <RowDefinition Height="Auto"/>
              <RowDefinition Height="Auto"/>
              <RowDefinition Height="Auto"/>
              <RowDefinition Height="Auto"/>
              <RowDefinition Height="*"/>
              <RowDefinition Height="Auto"/>
            </Grid.RowDefinitions>

            <TextBlock Grid.Row="0" Text="ENGINE" FontSize="11" FontWeight="Bold" Foreground="#7b5cff" Margin="2,0,0,7"/>

            <Grid Grid.Row="1" Margin="0,0,0,14">
              <Grid.ColumnDefinitions>
                <ColumnDefinition Width="*"/>
                <ColumnDefinition Width="10"/>
                <ColumnDefinition Width="*"/>
              </Grid.ColumnDefinitions>
              <RadioButton x:Name="RadComfy" Grid.Column="0" GroupName="Engine" Style="{StaticResource CardRadio}">
                <StackPanel>
                  <StackPanel Orientation="Horizontal">
                    <TextBlock Text="ComfyUI" FontSize="13.5" FontWeight="SemiBold"/>
                    <Border x:Name="BadgeRecComfy" Visibility="Collapsed" Background="#132a22" CornerRadius="4" Padding="5,1" Margin="6,0,0,0" VerticalAlignment="Center">
                      <TextBlock Text="Recommended" FontSize="9.5" FontWeight="SemiBold" Foreground="#34d399"/>
                    </Border>
                  </StackPanel>
                  <TextBlock Text="Full features &amp; LoRA training. Best with 12 GB+ VRAM." FontSize="11.5" Foreground="#9b9ba8" TextWrapping="Wrap" Margin="0,3,0,0"/>
                </StackPanel>
              </RadioButton>
              <RadioButton x:Name="RadCpp" Grid.Column="2" GroupName="Engine" Style="{StaticResource CardRadio}">
                <StackPanel>
                  <StackPanel Orientation="Horizontal">
                    <TextBlock Text="yue2.cpp" FontSize="13.5" FontWeight="SemiBold"/>
                    <Border x:Name="BadgeRecCpp" Visibility="Collapsed" Background="#132a22" CornerRadius="4" Padding="5,1" Margin="6,0,0,0" VerticalAlignment="Center">
                      <TextBlock Text="Recommended" FontSize="9.5" FontWeight="SemiBold" Foreground="#34d399"/>
                    </Border>
                  </StackPanel>
                  <TextBlock Text="Compact native engine for 4–8 GB GPUs. No LoRA training." FontSize="11.5" Foreground="#9b9ba8" TextWrapping="Wrap" Margin="0,3,0,0"/>
                </StackPanel>
              </RadioButton>
            </Grid>

            <TextBlock Grid.Row="2" Text="MODEL QUALITY &amp; GPU MEMORY" FontSize="11" FontWeight="Bold" Foreground="#7b5cff" Margin="2,0,0,7"/>

            <!-- Model Tier Radio Stack (4 slots, dynamically labelled for active engine) -->
            <StackPanel Grid.Row="3">
              <RadioButton x:Name="RadTier1" GroupName="ModelTier" Style="{StaticResource CardRadio}" Margin="0,0,0,7">
                <Grid>
                  <Grid.ColumnDefinitions>
                    <ColumnDefinition Width="*"/>
                    <ColumnDefinition Width="Auto"/>
                  </Grid.ColumnDefinitions>
                  <StackPanel Grid.Column="0">
                    <StackPanel Orientation="Horizontal">
                      <TextBlock x:Name="Tier1Title" Text="Full quality (BF16)" FontSize="13" FontWeight="SemiBold"/>
                      <Border x:Name="Tier1Rec" Visibility="Collapsed" Background="#132a22" CornerRadius="4" Padding="5,1" Margin="6,0,0,0">
                        <TextBlock Text="Recommended" FontSize="9.5" FontWeight="SemiBold" Foreground="#34d399"/>
                      </Border>
                    </StackPanel>
                    <TextBlock x:Name="Tier1Desc" Text="Best fidelity · 12 GB+ VRAM" FontSize="11" Foreground="#9b9ba8" Margin="0,2,0,0"/>
                  </StackPanel>
                  <TextBlock x:Name="Tier1Size" Grid.Column="1" Text="7.8 GB" FontSize="11.5" Foreground="#9b9ba8" VerticalAlignment="Center" Margin="8,0,0,0"/>
                </Grid>
              </RadioButton>

              <RadioButton x:Name="RadTier2" GroupName="ModelTier" Style="{StaticResource CardRadio}" Margin="0,0,0,7">
                <Grid>
                  <Grid.ColumnDefinitions>
                    <ColumnDefinition Width="*"/>
                    <ColumnDefinition Width="Auto"/>
                  </Grid.ColumnDefinitions>
                  <StackPanel Grid.Column="0">
                    <StackPanel Orientation="Horizontal">
                      <TextBlock x:Name="Tier2Title" Text="Standard (Q8)" FontSize="13" FontWeight="SemiBold"/>
                      <Border x:Name="Tier2Rec" Visibility="Collapsed" Background="#132a22" CornerRadius="4" Padding="5,1" Margin="6,0,0,0">
                        <TextBlock Text="Recommended" FontSize="9.5" FontWeight="SemiBold" Foreground="#34d399"/>
                      </Border>
                    </StackPanel>
                    <TextBlock x:Name="Tier2Desc" Text="Near full quality in half the memory · 8 GB+ VRAM" FontSize="11" Foreground="#9b9ba8" Margin="0,2,0,0"/>
                  </StackPanel>
                  <TextBlock x:Name="Tier2Size" Grid.Column="1" Text="3.8 GB" FontSize="11.5" Foreground="#9b9ba8" VerticalAlignment="Center" Margin="8,0,0,0"/>
                </Grid>
              </RadioButton>

              <RadioButton x:Name="RadTier3" GroupName="ModelTier" Style="{StaticResource CardRadio}" Margin="0,0,0,7">
                <Grid>
                  <Grid.ColumnDefinitions>
                    <ColumnDefinition Width="*"/>
                    <ColumnDefinition Width="Auto"/>
                  </Grid.ColumnDefinitions>
                  <StackPanel Grid.Column="0">
                    <StackPanel Orientation="Horizontal">
                      <TextBlock x:Name="Tier3Title" Text="Compact (Q6)" FontSize="13" FontWeight="SemiBold"/>
                      <Border x:Name="Tier3Rec" Visibility="Collapsed" Background="#132a22" CornerRadius="4" Padding="5,1" Margin="6,0,0,0">
                        <TextBlock Text="Recommended" FontSize="9.5" FontWeight="SemiBold" Foreground="#34d399"/>
                      </Border>
                    </StackPanel>
                    <TextBlock x:Name="Tier3Desc" Text="Songs to about 4–5 min (12288 context) · 6 GB GPUs" FontSize="11" Foreground="#9b9ba8" Margin="0,2,0,0"/>
                  </StackPanel>
                  <TextBlock x:Name="Tier3Size" Grid.Column="1" Text="2.9 GB" FontSize="11.5" Foreground="#9b9ba8" VerticalAlignment="Center" Margin="8,0,0,0"/>
                </Grid>
              </RadioButton>

              <RadioButton x:Name="RadTier4" GroupName="ModelTier" Style="{StaticResource CardRadio}">
                <Grid>
                  <Grid.ColumnDefinitions>
                    <ColumnDefinition Width="*"/>
                    <ColumnDefinition Width="Auto"/>
                  </Grid.ColumnDefinitions>
                  <StackPanel Grid.Column="0">
                    <StackPanel Orientation="Horizontal">
                      <TextBlock x:Name="Tier4Title" Text="Low-VRAM (Q5)" FontSize="13" FontWeight="SemiBold"/>
                      <Border x:Name="Tier4Rec" Visibility="Collapsed" Background="#132a22" CornerRadius="4" Padding="5,1" Margin="6,0,0,0">
                        <TextBlock Text="Recommended" FontSize="9.5" FontWeight="SemiBold" Foreground="#34d399"/>
                      </Border>
                    </StackPanel>
                    <TextBlock x:Name="Tier4Desc" Text="Smallest model, songs to about 2–3 min (8192 context) · 4–6 GB GPUs" FontSize="11" Foreground="#9b9ba8" Margin="0,2,0,0"/>
                  </StackPanel>
                  <TextBlock x:Name="Tier4Size" Grid.Column="1" Text="2.6 GB" FontSize="11.5" Foreground="#9b9ba8" VerticalAlignment="Center" Margin="8,0,0,0"/>
                </Grid>
              </RadioButton>
            </StackPanel>

            <!-- Install folder -->
            <StackPanel Grid.Row="5" Margin="0,12,0,0">
              <TextBlock x:Name="FolderLabel" Text="INSTALL FOLDER" FontSize="11" FontWeight="Bold" Foreground="#7b5cff" Margin="2,0,0,5"/>
              <Grid>
                <Grid.ColumnDefinitions>
                  <ColumnDefinition Width="*"/>
                  <ColumnDefinition Width="Auto"/>
                </Grid.ColumnDefinitions>
                <Border Grid.Column="0" Background="#101016" BorderBrush="#2a2a36" BorderThickness="1" CornerRadius="7" Padding="10,7">
                  <TextBox x:Name="TxtInstallDir" Background="Transparent" BorderThickness="0" Foreground="#e4e4ee" FontSize="12" IsReadOnly="True"/>
                </Border>
                <Button x:Name="BtnBrowse" Grid.Column="1" Content="Browse..." Style="{StaticResource SecondaryBtn}" Margin="8,0,0,0" Padding="12,6"/>
              </Grid>
            </StackPanel>
          </Grid>

          <!-- RIGHT COLUMN: Optional Add-ons -->
          <Grid Grid.Column="2">
            <Grid.RowDefinitions>
              <RowDefinition Height="Auto"/>
              <RowDefinition Height="*"/>
            </Grid.RowDefinitions>
            <TextBlock Grid.Row="0" Text="OPTIONAL ADD-ONS" FontSize="11" FontWeight="Bold" Foreground="#7b5cff" Margin="2,0,0,7"/>
            <ScrollViewer Grid.Row="1" VerticalScrollBarVisibility="Auto" HorizontalScrollBarVisibility="Disabled">
            <StackPanel>
              <CheckBox x:Name="ChkLyrics" Style="{StaticResource AddonCheck}">
                <Grid>
                  <Grid.ColumnDefinitions><ColumnDefinition Width="*"/><ColumnDefinition Width="Auto"/></Grid.ColumnDefinitions>
                  <StackPanel>
                    <TextBlock Text="Lyric drafts (Gemma 4)" FontSize="13" FontWeight="SemiBold"/>
                    <TextBlock Text="Local lyric writing &amp; song analysis (skip if using external LLM)" FontSize="11" Foreground="#9b9ba8" TextWrapping="Wrap"/>
                  </StackPanel>
                  <TextBlock x:Name="SizeLyrics" Grid.Column="1" Text="8.0 GB" FontSize="11.5" Foreground="#9b9ba8" VerticalAlignment="Center" Margin="8,0,0,0"/>
                </Grid>
              </CheckBox>

              <CheckBox x:Name="ChkPictures" Style="{StaticResource AddonCheck}">
                <Grid>
                  <Grid.ColumnDefinitions><ColumnDefinition Width="*"/><ColumnDefinition Width="Auto"/></Grid.ColumnDefinitions>
                  <StackPanel>
                    <TextBlock Text="Take pictures — FLUX.2 [klein]" FontSize="13" FontWeight="SemiBold"/>
                    <TextBlock Text="Local cover art for each take on your GPU" FontSize="11" Foreground="#9b9ba8" TextWrapping="Wrap"/>
                  </StackPanel>
                  <TextBlock x:Name="SizePictures" Grid.Column="1" Text="8.2 GB" FontSize="11.5" Foreground="#9b9ba8" VerticalAlignment="Center" Margin="8,0,0,0"/>
                </Grid>
              </CheckBox>

              <CheckBox x:Name="ChkFibo" Style="{StaticResource AddonCheck}">
                <Grid>
                  <Grid.ColumnDefinitions><ColumnDefinition Width="*"/><ColumnDefinition Width="Auto"/></Grid.ColumnDefinitions>
                  <StackPanel>
                    <TextBlock Text="Take pictures — FIBO 2.0" FontSize="13" FontWeight="SemiBold"/>
                    <TextBlock x:Name="DescFibo" Text="Photorealistic artwork · ComfyUI &amp; 16 GB GPU (CC BY-NC)" FontSize="11" Foreground="#9b9ba8" TextWrapping="Wrap"/>
                  </StackPanel>
                  <TextBlock x:Name="SizeFibo" Grid.Column="1" Text="15.6 GB" FontSize="11.5" Foreground="#9b9ba8" VerticalAlignment="Center" Margin="8,0,0,0"/>
                </Grid>
              </CheckBox>

              <CheckBox x:Name="ChkVideos" Style="{StaticResource AddonCheck}">
                <Grid>
                  <Grid.ColumnDefinitions><ColumnDefinition Width="*"/><ColumnDefinition Width="Auto"/></Grid.ColumnDefinitions>
                  <StackPanel>
                    <TextBlock Text="Music videos (LTX-2.5)" FontSize="13" FontWeight="SemiBold"/>
                    <TextBlock x:Name="DescVideos" Text="A video for any take, made on this PC · ComfyUI &amp; 16 GB GPU" FontSize="11" Foreground="#9b9ba8" TextWrapping="Wrap"/>
                  </StackPanel>
                  <TextBlock x:Name="SizeVideos" Grid.Column="1" Text="39.7 GB" FontSize="11.5" Foreground="#9b9ba8" VerticalAlignment="Center" Margin="8,0,0,0"/>
                </Grid>
              </CheckBox>

              <CheckBox x:Name="ChkLoras" Style="{StaticResource AddonCheck}">
                <Grid>
                  <Grid.ColumnDefinitions><ColumnDefinition Width="*"/><ColumnDefinition Width="Auto"/></Grid.ColumnDefinitions>
                  <StackPanel>
                    <TextBlock Text="Style LoRAs (41 styles)" FontSize="13" FontWeight="SemiBold"/>
                    <TextBlock Text="Chanson, J-pop, dream pop, hip-hop, concept sliders &amp; more" FontSize="11" Foreground="#9b9ba8" TextWrapping="Wrap"/>
                  </StackPanel>
                  <TextBlock x:Name="SizeLoras" Grid.Column="1" Text="4.2 GB" FontSize="11.5" Foreground="#9b9ba8" VerticalAlignment="Center" Margin="8,0,0,0"/>
                </Grid>
              </CheckBox>

              <CheckBox x:Name="ChkVoices" Style="{StaticResource AddonCheck}">
                <Grid>
                  <Grid.ColumnDefinitions><ColumnDefinition Width="*"/><ColumnDefinition Width="Auto"/></Grid.ColumnDefinitions>
                  <StackPanel>
                    <TextBlock Text="Recorded voices (Applio RVC)" FontSize="13" FontWeight="SemiBold"/>
                    <TextBlock Text="Train and sing takes in your own or custom voices" FontSize="11" Foreground="#9b9ba8" TextWrapping="Wrap"/>
                  </StackPanel>
                  <TextBlock x:Name="SizeVoices" Grid.Column="1" Text="4.0 GB" FontSize="11.5" Foreground="#9b9ba8" VerticalAlignment="Center" Margin="8,0,0,0"/>
                </Grid>
              </CheckBox>

              <CheckBox x:Name="ChkVoiceRefineGAN" Style="{StaticResource AddonCheck}">
                <Grid>
                  <Grid.ColumnDefinitions><ColumnDefinition Width="*"/><ColumnDefinition Width="Auto"/></Grid.ColumnDefinitions>
                  <StackPanel>
                    <TextBlock Text="RefineGAN 32k voice trainer (optional)" FontSize="13" FontWeight="SemiBold"/>
                    <TextBlock Text="Higher-clarity voice training with Spin-v2 (or download in-app later)" FontSize="11" Foreground="#9b9ba8" TextWrapping="Wrap"/>
                  </StackPanel>
                  <TextBlock x:Name="SizeVoiceRefineGAN" Grid.Column="1" Text="674 MB" FontSize="11.5" Foreground="#9b9ba8" VerticalAlignment="Center" Margin="8,0,0,0"/>
                </Grid>
              </CheckBox>

              <CheckBox x:Name="ChkDemos" Style="{StaticResource AddonCheck}">
                <Grid>
                  <Grid.ColumnDefinitions><ColumnDefinition Width="*"/><ColumnDefinition Width="Auto"/></Grid.ColumnDefinitions>
                  <StackPanel>
                    <TextBlock Text="Starter Pack (demo songs)" FontSize="13" FontWeight="SemiBold"/>
                    <TextBlock Text="Ready-to-play demo takes, artwork, voice &amp; style LoRAs" FontSize="11" Foreground="#9b9ba8" TextWrapping="Wrap"/>
                  </StackPanel>
                  <TextBlock x:Name="SizeDemos" Grid.Column="1" Text="1.7 GB" FontSize="11.5" Foreground="#9b9ba8" VerticalAlignment="Center" Margin="8,0,0,0"/>
                </Grid>
              </CheckBox>

              <CheckBox x:Name="ChkClickTrack" Style="{StaticResource AddonCheck}">
                <Grid>
                  <Grid.ColumnDefinitions><ColumnDefinition Width="*"/><ColumnDefinition Width="Auto"/></Grid.ColumnDefinitions>
                  <StackPanel>
                    <TextBlock Text="Click track (Beat This!)" FontSize="13" FontWeight="SemiBold"/>
                    <TextBlock Text="Beat-tracked click overlay &amp; MP3 export on CPU" FontSize="11" Foreground="#9b9ba8" TextWrapping="Wrap"/>
                  </StackPanel>
                  <TextBlock x:Name="SizeClickTrack" Grid.Column="1" Text="78 MB" FontSize="11.5" Foreground="#9b9ba8" VerticalAlignment="Center" Margin="8,0,0,0"/>
                </Grid>
              </CheckBox>

              <CheckBox x:Name="ChkLyricSync" Style="{StaticResource AddonCheck}">
                <Grid>
                  <Grid.ColumnDefinitions><ColumnDefinition Width="*"/><ColumnDefinition Width="Auto"/></Grid.ColumnDefinitions>
                  <StackPanel>
                    <TextBlock Text="Lyric sync (MMS-FA)" FontSize="13" FontWeight="SemiBold"/>
                    <TextBlock Text="Waveform lyric alignment for karaoke &amp; Piano Roll sync" FontSize="11" Foreground="#9b9ba8" TextWrapping="Wrap"/>
                  </StackPanel>
                  <TextBlock x:Name="SizeLyricSync" Grid.Column="1" Text="1.2 GB" FontSize="11.5" Foreground="#9b9ba8" VerticalAlignment="Center" Margin="8,0,0,0"/>
                </Grid>
              </CheckBox>

              <CheckBox x:Name="ChkRoformer" Style="{StaticResource AddonCheck}" Margin="0">
                <Grid>
                  <Grid.ColumnDefinitions><ColumnDefinition Width="*"/><ColumnDefinition Width="Auto"/></Grid.ColumnDefinitions>
                  <StackPanel>
                    <TextBlock Text="RoFormer stems (clean + karaoke)" FontSize="13" FontWeight="SemiBold"/>
                    <TextBlock Text="BS-RoFormer &amp; Mel-Band Karaoke weights (switch in Settings)" FontSize="11" Foreground="#9b9ba8" TextWrapping="Wrap"/>
                  </StackPanel>
                  <TextBlock x:Name="SizeRoformer" Grid.Column="1" Text="1.5 GB" FontSize="11.5" Foreground="#9b9ba8" VerticalAlignment="Center" Margin="8,0,0,0"/>
                </Grid>
              </CheckBox>
            </StackPanel>
            </ScrollViewer>
          </Grid>
        </Grid>

        <!-- ==================== PAGE 3: INSTALLING ==================== -->
        <Grid x:Name="PageInstall" Visibility="Collapsed">
          <Grid.RowDefinitions>
            <RowDefinition Height="Auto"/>
            <RowDefinition Height="Auto"/>
            <RowDefinition Height="Auto"/>
            <RowDefinition Height="Auto"/>
            <RowDefinition Height="*"/>
          </Grid.RowDefinitions>

          <!-- Running-instance warning (shown only if Yeufonic.exe is running) -->
          <Border x:Name="RunningBanner" Grid.Row="0" Visibility="Collapsed" Background="#2a1f10" BorderBrush="#b45309"
                  BorderThickness="1" CornerRadius="10" Padding="14,10" Margin="0,0,0,12">
            <Grid>
              <Grid.ColumnDefinitions>
                <ColumnDefinition Width="*"/>
                <ColumnDefinition Width="Auto"/>
              </Grid.ColumnDefinitions>
              <StackPanel>
                <TextBlock Text="$AppName is currently running" FontSize="13.5" FontWeight="SemiBold" Foreground="#fbbf24"/>
                <TextBlock Text="Right-click the Yeufonic icon in your system tray and choose Quit, wait a few seconds, then click Retry."
                           FontSize="12" Foreground="#f3d69b" TextWrapping="Wrap" Margin="0,2,0,0"/>
              </StackPanel>
              <Button x:Name="BtnRetryClose" Grid.Column="1" Content="Retry" Style="{StaticResource PrimaryBtn}" Padding="16,7" VerticalAlignment="Center" Margin="12,0,0,0"/>
            </Grid>
          </Border>

          <!-- Progress header -->
          <StackPanel Grid.Row="1" Margin="0,4,0,14">
            <TextBlock x:Name="InstallTitleText" Text="Installing $AppName..." FontSize="20" FontWeight="Bold" Foreground="#ffffff"/>
            <TextBlock x:Name="InstallStepText" Text="Preparing files..." FontSize="13" Foreground="#c4b5fd" Margin="0,4,0,0"/>
            <TextBlock x:Name="InstallDetailText" Text="Downloads resume automatically if interrupted." FontSize="11.5" Foreground="#9b9ba8" Margin="0,2,0,0"/>
          </StackPanel>

          <!-- Smooth gradient progress bar -->
          <Grid Grid.Row="2" Margin="0,0,0,14">
            <Border x:Name="ProgressTrack" Height="12" CornerRadius="6" Background="#1a1a24" BorderBrush="#2a2a38" BorderThickness="1">
              <Grid>
                <Border x:Name="ProgressFill" HorizontalAlignment="Left" Width="24" CornerRadius="5" Background="{StaticResource AccentGradient}"/>
              </Grid>
            </Border>
            <TextBlock x:Name="ProgressPctText" Text="0%" FontSize="11" Foreground="#9b9ba8" HorizontalAlignment="Right" Margin="0,16,0,0"/>
          </Grid>

          <!-- Log drawer toggle + Copy button -->
          <Grid Grid.Row="3" Margin="0,2,0,8">
            <Grid.ColumnDefinitions>
              <ColumnDefinition Width="Auto"/>
              <ColumnDefinition Width="*"/>
              <ColumnDefinition Width="Auto"/>
            </Grid.ColumnDefinitions>
            <Button x:Name="BtnToggleLog" Grid.Column="0" Content="Hide install log &#x25B4;" Style="{StaticResource SecondaryBtn}" Padding="12,5" FontSize="12"/>
            <StackPanel Grid.Column="2" Orientation="Horizontal">
              <Button x:Name="BtnOpenLog" Content="Open log file" Style="{StaticResource SecondaryBtn}" Padding="12,5" FontSize="12" Visibility="Collapsed" Margin="0,0,8,0"/>
              <Button x:Name="BtnCopyLog" Content="Copy log" Style="{StaticResource SecondaryBtn}" Padding="12,5" FontSize="12"/>
            </StackPanel>
          </Grid>

          <!-- Live log output box -->
          <Border x:Name="LogPanel" Grid.Row="4" Background="#0c0c11" BorderBrush="#242432" BorderThickness="1" CornerRadius="9" Padding="10,8">
            <TextBox x:Name="LogBox" IsReadOnly="True" TextWrapping="Wrap" VerticalScrollBarVisibility="Auto"
                     Background="Transparent" BorderThickness="0" Foreground="#b8b8c8"
                     FontFamily="Consolas, Courier New" FontSize="11.5"/>
          </Border>
        </Grid>

        <!-- ==================== PAGE 4: DONE ==================== -->
        <Grid x:Name="PageDone" Visibility="Collapsed">
          <StackPanel VerticalAlignment="Center" HorizontalAlignment="Center" MaxWidth="640">
            <Border Width="68" Height="68" CornerRadius="34" Background="#132a22" BorderBrush="#34d399" BorderThickness="2"
                    HorizontalAlignment="Center" Margin="0,0,0,18">
              <TextBlock Text="&#x2713;" FontSize="32" FontWeight="Bold" Foreground="#34d399" HorizontalAlignment="Center" VerticalAlignment="Center"/>
            </Border>
            <TextBlock x:Name="DoneTitleText" Text="$AppName $Version is ready!" FontSize="24" FontWeight="Bold" Foreground="#ffffff" TextAlignment="Center"/>
            <TextBlock x:Name="DoneSubText" Text="Shortcuts have been added to your Start Menu and Desktop."
                       FontSize="13.5" Foreground="#9b9ba8" TextAlignment="Center" TextWrapping="Wrap" Margin="0,8,0,22"/>
            <Border Background="#14141a" BorderBrush="#262635" BorderThickness="1" CornerRadius="10" Padding="16,12" Margin="0,0,0,22">
              <StackPanel>
                <TextBlock x:Name="DoneSummaryEngine" Text="" FontSize="12.5" Foreground="#e4e4ee"/>
                <TextBlock x:Name="DoneSummaryPath" Text="" FontSize="12" Foreground="#9b9ba8" Margin="0,4,0,0"/>
              </StackPanel>
            </Border>
            <CheckBox x:Name="ChkLaunchNow" IsChecked="True" Style="{StaticResource InlineCheck}" HorizontalAlignment="Center"
                      Content="Launch $AppName when I click Finish"/>
          </StackPanel>
        </Grid>
      </Grid>

      <!-- Bottom Footer Bar -->
      <Border Grid.Row="2" Background="#101016" BorderBrush="#20202b" BorderThickness="0,1,0,0" Padding="24,0">
        <Grid>
          <Grid.ColumnDefinitions>
            <ColumnDefinition Width="*"/>
            <ColumnDefinition Width="Auto"/>
          </Grid.ColumnDefinitions>

          <!-- Left status / total download size -->
          <StackPanel Grid.Column="0" VerticalAlignment="Center">
            <TextBlock x:Name="FooterPrimaryText" Text="" FontSize="12.5" FontWeight="SemiBold" Foreground="#e4e4ee"/>
            <TextBlock x:Name="FooterSecondaryText" Text="" FontSize="11.5" Foreground="#9b9ba8"/>
          </StackPanel>

          <!-- Right navigation buttons -->
          <StackPanel Grid.Column="1" Orientation="Horizontal" VerticalAlignment="Center">
            <Button x:Name="BtnBack" Content="&#x2190; Back" Style="{StaticResource SecondaryBtn}" Visibility="Collapsed" Margin="0,0,10,0"/>
            <Button x:Name="BtnCancel" Content="Cancel" Style="{StaticResource SecondaryBtn}" Margin="0,0,10,0"/>
            <Button x:Name="BtnNext" Content="Next &#x2192;" Style="{StaticResource PrimaryBtn}"/>
          </StackPanel>
        </Grid>
      </Border>
    </Grid>
  </Border>
</Window>
"@

$reader = New-Object System.Xml.XmlNodeReader $xaml
$Window = [Windows.Markup.XamlReader]::Load($reader)

# Icon from payload
$icoPath = Join-Path $PayloadDir 'yeufonic.ico'
if (Test-Path $icoPath) {
    try { $Window.Icon = [Windows.Media.Imaging.BitmapFrame]::Create([Uri]$icoPath) } catch {}
}

# Helper to grab named controls
function Ctrl([string]$Name) { return $Window.FindName($Name) }

$PageWelcome = Ctrl 'PageWelcome'
$PageSetup   = Ctrl 'PageSetup'
$PageInstall = Ctrl 'PageInstall'
$PageDone    = Ctrl 'PageDone'

$BtnMin      = Ctrl 'BtnMin'
$BtnClose    = Ctrl 'BtnClose'
$BtnBack     = Ctrl 'BtnBack'
$BtnCancel   = Ctrl 'BtnCancel'
$BtnNext     = Ctrl 'BtnNext'

$RadComfy    = Ctrl 'RadComfy'
$RadCpp      = Ctrl 'RadCpp'
$RadTier1    = Ctrl 'RadTier1'
$RadTier2    = Ctrl 'RadTier2'
$RadTier3    = Ctrl 'RadTier3'
$RadTier4    = Ctrl 'RadTier4'

$ChkAcceptTerms = Ctrl 'ChkAcceptTerms'
$ChkLyrics      = Ctrl 'ChkLyrics'
$ChkPictures    = Ctrl 'ChkPictures'
$ChkFibo        = Ctrl 'ChkFibo'
$ChkVideos      = Ctrl 'ChkVideos'
$ChkLoras       = Ctrl 'ChkLoras'
$ChkVoices      = Ctrl 'ChkVoices'
$ChkVoiceRefineGAN = Ctrl 'ChkVoiceRefineGAN'
$ChkDemos       = Ctrl 'ChkDemos'
$ChkClickTrack  = Ctrl 'ChkClickTrack'
$ChkLyricSync   = Ctrl 'ChkLyricSync'
$ChkRoformer    = Ctrl 'ChkRoformer'
$ChkLaunchNow   = Ctrl 'ChkLaunchNow'

$TxtInstallDir  = Ctrl 'TxtInstallDir'
$BtnBrowse      = Ctrl 'BtnBrowse'
$LogBox         = Ctrl 'LogBox'
$LogPanel       = Ctrl 'LogPanel'
$UiScale        = Ctrl 'UiScale'
$ProgressTrack  = Ctrl 'ProgressTrack'
$ProgressFill   = Ctrl 'ProgressFill'

# ------------------------------------------------------------------- state & UI logic
$script:CurrentPage     = 1
$script:SelectedComfy   = $InitComfyTier
$script:SelectedCpp     = $InitCppTier
$script:IsInstalling    = $false
$script:InstallSuccess  = $false
$script:InstallFailed   = $false
$script:SetupProcess    = $null
$script:LogVisible      = $true
$script:ProgressPct     = 0.0
$script:CurrentDownload = ''
$script:LastLogLines    = New-Object System.Collections.Generic.List[string]
$script:StepMap = @(
    @{ Match = '^==\s*Checking this PC';         Pct = 14; Label = 'Checking your PC and GPU...' }
    @{ Match = '^==\s*Tools';                    Pct = 22; Label = 'Setting up Python & audio tools...' }
    @{ Match = '^==\s*The engine';               Pct = 36; Label = 'Setting up the music engine...' }
    @{ Match = '^==\s*The app$';                 Pct = 48; Label = 'Installing Yeufonic app dependencies...' }
    @{ Match = '^==\s*The models';               Pct = 58; Label = 'Downloading YuE2 models (the long part)...' }
    @{ Match = "^==\s*The app's own models";     Pct = 70; Label = 'Downloading lyric timing & stem models...' }
    @{ Match = '^==\s*Recorded voices';          Pct = 78; Label = 'Setting up Recorded voices (Applio RVC)...' }
    @{ Match = '^==\s*RefineGAN';                Pct = 80; Label = 'Downloading RefineGAN 32k voice trainer models...' }
    @{ Match = '^==\s*Whisper';                  Pct = 83; Label = 'Downloading Whisper model...' }
    @{ Match = '^==\s*Gemma';                    Pct = 88; Label = 'Downloading Gemma 4 for lyric drafts...' }
    @{ Match = '^==\s*SoundFonts';               Pct = 92; Label = 'Downloading SoundFonts...' }
    @{ Match = '^==\s*Click track';              Pct = 94; Label = 'Downloading Beat This! click track model...' }
    @{ Match = '^==\s*Lyric sync';               Pct = 95; Label = 'Downloading MMS-FA lyric sync model...' }
    @{ Match = '^==\s*RoFormer stem';            Pct = 96; Label = 'Downloading RoFormer stem models...' }
    @{ Match = '^==\s*Starter Pack';             Pct = 97; Label = 'Downloading Starter Pack demo songs...' }
    @{ Match = '^==\s*Finished';                 Pct = 99; Label = 'Finishing up...' }
)

function Set-Progress([double]$Pct, [string]$StepLabel = '', [string]$Detail = '') {
    $clamped = [math]::Max(0.0, [math]::Min(100.0, $Pct))
    if ($clamped -gt $script:ProgressPct -or $clamped -eq 0) { $script:ProgressPct = $clamped }
    $barMax = if ($ProgressTrack -and $ProgressTrack.ActualWidth -gt 4) { $ProgressTrack.ActualWidth - 2.0 } else { 920.0 }
    $ProgressFill.Width = [math]::Max(18.0, ($barMax * $script:ProgressPct / 100.0))
    (Ctrl 'ProgressPctText').Text = ('{0:N0}%' -f $script:ProgressPct)
    if ($StepLabel) { (Ctrl 'InstallStepText').Text = $StepLabel }
    if ($Detail)    { (Ctrl 'InstallDetailText').Text = $Detail }
}

function Append-Log([string]$Line) {
    if ($null -eq $Line) { return }
    # Filter noisy carriage-return progress bars unless they contain a percentage
    $clean = $Line.TrimEnd()
    if (-not $clean) { return }
    $LogBox.AppendText("$clean`r`n")
    $LogBox.ScrollToEnd()
}

function Set-PillStyle([int]$Index, [string]$State) {
    $bd  = Ctrl "Pill$Index"
    $txt = Ctrl "Pill${Index}Text"
    switch ($State) {
        'active' {
            $bd.Background  = [Windows.Media.BrushConverter]::new().ConvertFromString('#221e38')
            $txt.Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString('#c4b5fd')
            $txt.FontWeight = 'SemiBold'
        }
        'done' {
            $bd.Background  = [Windows.Media.BrushConverter]::new().ConvertFromString('#132a22')
            $txt.Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString('#34d399')
            $txt.FontWeight = 'SemiBold'
        }
        default {
            $bd.Background  = [Windows.Media.Brushes]::Transparent
            $txt.Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString('#6e6e80')
            $txt.FontWeight = 'Normal'
        }
    }
}

function Update-StepPills {
    for ($i = 1; $i -le 4; $i++) {
        if ($i -lt $script:CurrentPage)      { Set-PillStyle $i 'done' }
        elseif ($i -eq $script:CurrentPage)  { Set-PillStyle $i 'active' }
        else                                 { Set-PillStyle $i 'idle' }
    }
}

# LTX-2.5, which films music videos: installed when every one of its files is there.
$VideoModelFiles = @(
    'diffusion_models\ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors',
    'text_encoders\gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors',
    'vae\ltx-2.5-video-vae-bf16.safetensors',
    'vae\ltx-2.5-audio-vae-bf16.safetensors',
    'latent_upscale_models\ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors'
)

function Get-InstalledFlags([string]$Dir) {
    return @{
        ComfyBf16 = Test-Path (Join-Path $Dir 'engine\ComfyUI\models\checkpoints\yue2_3b_bf16.safetensors')
        ComfyInt8 = Test-Path (Join-Path $Dir 'engine\ComfyUI\models\checkpoints\yue2_3b_int8_convrot.safetensors')
        CppBf16   = Test-Path (Join-Path $Dir 'engine\ComfyUI\models\yue2cpp\YuE2-3B-BF16.gguf')
        CppQ8     = Test-Path (Join-Path $Dir 'engine\ComfyUI\models\yue2cpp\YuE2-3B-Q8_0.gguf')
        CppQ6     = Test-Path (Join-Path $Dir 'engine\ComfyUI\models\yue2cpp\YuE2-3B-Q6_K.gguf')
        CppQ5     = Test-Path (Join-Path $Dir 'engine\ComfyUI\models\yue2cpp\YuE2-3B-Q5_K_M.gguf')
        LyricsComfy = Test-Path (Join-Path $Dir 'engine\ComfyUI\models\text_encoders\gemma4_e4b_it_int8_convrot.safetensors')
        LyricsCpp   = Test-Path (Join-Path $Dir 'engine\ComfyUI\models\ollama\manifests')
        Pictures    = Test-Path (Join-Path $Dir 'engine\ComfyUI\models\diffusion_models\flux-2-klein-4b-fp8.safetensors')
        Fibo        = Test-Path (Join-Path $Dir 'engine\ComfyUI\models\diffusion_models\fibo2_dev_int8_convrot.safetensors')
        Videos      = @($VideoModelFiles | Where-Object { -not (Test-Path (Join-Path $Dir "engine\ComfyUI\models\$_")) }).Count -eq 0
        Loras       = Test-Path (Join-Path $Dir 'engine\ComfyUI\models\loras\chnsn_cabaret.safetensors')
        Voices         = Test-Path (Join-Path $Dir 'voice\venv\Scripts\python.exe')
        VoiceRefineGAN = (Test-Path (Join-Path $Dir 'voice\models\assets\pretraineds\refinegan\f0G32k.pth')) -and (Test-Path (Join-Path $Dir 'voice\models\assets\embedders\spin-v2\pytorch_model.bin'))
        Demos          = Test-Path (Join-Path $Dir 'state\starter-pack.done')
        ClickTrack  = Test-Path (Join-Path $Dir 'data\models\beat_this\final0.ckpt')
        LyricSync   = (Test-Path (Join-Path $Dir 'engine\ComfyUI\models\align\hub\checkpoints\model.pt')) -or (Test-Path (Join-Path $Dir 'data\models\align\hub\checkpoints\model.pt'))
        RoformerBs  = (Test-Path (Join-Path $Dir 'engine\ComfyUI\models\roformer\model_bs_roformer_ep_317_sdr_12.9755.ckpt')) -or (Test-Path (Join-Path $Dir 'engine\ComfyUI\models\voice\assets\pymss\vocal\vocal_extraction\model_bs_roformer_ep_317_sdr_12.9755.ckpt')) -or (Test-Path (Join-Path $Dir 'data\models\roformer\model_bs_roformer_ep_317_sdr_12.9755.ckpt'))
        RoformerMel = (Test-Path (Join-Path $Dir 'engine\ComfyUI\models\roformer\mel_band_roformer_karaoke_aufr33_viperx_sdr_10.1956.ckpt')) -or (Test-Path (Join-Path $Dir 'data\models\roformer\mel_band_roformer_karaoke_aufr33_viperx_sdr_10.1956.ckpt'))
    }
}

function Set-SizeLabel([string]$CtrlName, [bool]$IsInstalled, [double]$SizeGB) {
    $tb = Ctrl $CtrlName
    if ($IsInstalled) {
        $tb.Text = 'Installed'
        $tb.Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString('#34d399')
        $tb.FontWeight = 'SemiBold'
    } else {
        $tb.Text = Format-GB $SizeGB
        $tb.Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString('#9b9ba8')
        $tb.FontWeight = 'Normal'
    }
}

function Refresh-SetupPage {
    $isCpp = [bool]$RadCpp.IsChecked
    $dir   = $TxtInstallDir.Text
    $inst  = Get-InstalledFlags $dir

    (Ctrl 'BadgeRecComfy').Visibility = if ($RecEngine -eq 'comfyui') { 'Visible' } else { 'Collapsed' }
    (Ctrl 'BadgeRecCpp').Visibility   = if ($RecEngine -eq 'yue2cpp') { 'Visible' } else { 'Collapsed' }

    if ($isCpp) {
        $RadTier4.Visibility = 'Visible'
        (Ctrl 'Tier1Title').Text = 'Full quality (BF16)'
        (Ctrl 'Tier1Desc').Text  = 'Full precision GGUF · 12 GB+ VRAM'
        Set-SizeLabel 'Tier1Size' $inst.CppBf16 7.2
        (Ctrl 'Tier1Rec').Visibility = 'Collapsed'

        (Ctrl 'Tier2Title').Text = 'Standard (Q8)'
        (Ctrl 'Tier2Desc').Text  = 'Near full quality in half the memory · 8 GB+ VRAM'
        Set-SizeLabel 'Tier2Size' $inst.CppQ8 3.8
        (Ctrl 'Tier2Rec').Visibility = if ($RecEngine -eq 'yue2cpp' -and $RecTier -eq 'q8') { 'Visible' } else { 'Collapsed' }

        (Ctrl 'Tier3Title').Text = 'Compact (Q6)'
        (Ctrl 'Tier3Desc').Text  = 'Songs to about 4–5 min (12288 context) · 6 GB GPUs'
        Set-SizeLabel 'Tier3Size' $inst.CppQ6 2.9
        (Ctrl 'Tier3Rec').Visibility = if ($RecEngine -eq 'yue2cpp' -and $RecTier -eq 'q6') { 'Visible' } else { 'Collapsed' }

        (Ctrl 'Tier4Title').Text = 'Low-VRAM (Q5)'
        (Ctrl 'Tier4Desc').Text  = 'Smallest model, songs to about 2–3 min (8192 context) · 4–6 GB GPUs'
        Set-SizeLabel 'Tier4Size' $inst.CppQ5 2.6
        (Ctrl 'Tier4Rec').Visibility = if ($RecEngine -eq 'yue2cpp' -and $RecTier -eq 'q5') { 'Visible' } else { 'Collapsed' }

        $RadTier1.IsChecked = ($script:SelectedCpp -eq 'bf16')
        $RadTier2.IsChecked = ($script:SelectedCpp -eq 'q8')
        $RadTier3.IsChecked = ($script:SelectedCpp -eq 'q6')
        $RadTier4.IsChecked = ($script:SelectedCpp -eq 'q5')

        # FIBO 2.0 is ComfyUI only
        $ChkFibo.IsChecked = $false
        $ChkFibo.IsEnabled = $false
        (Ctrl 'DescFibo').Text = 'ComfyUI engine only (switch to ComfyUI to enable)'
        # So are music videos
        $ChkVideos.IsChecked = $false
        $ChkVideos.IsEnabled = $false
        (Ctrl 'DescVideos').Text = 'ComfyUI engine only (switch to ComfyUI to enable)'
    } else {
        $RadTier4.Visibility = 'Collapsed'
        (Ctrl 'Tier1Title').Text = 'Full quality (BF16)'
        (Ctrl 'Tier1Desc').Text  = 'Best fidelity & full-speed LoRA training · 12 GB+ VRAM'
        Set-SizeLabel 'Tier1Size' $inst.ComfyBf16 7.8
        (Ctrl 'Tier1Rec').Visibility = if ($RecEngine -eq 'comfyui' -and $RecTier -eq 'bf16') { 'Visible' } else { 'Collapsed' }

        (Ctrl 'Tier2Title').Text = 'Compact (INT8)'
        (Ctrl 'Tier2Desc').Text  = 'Smaller model for 8–10 GB cards (LoRA training works)'
        Set-SizeLabel 'Tier2Size' $inst.ComfyInt8 4.0
        (Ctrl 'Tier2Rec').Visibility = 'Collapsed'

        (Ctrl 'Tier3Title').Text = 'Low-VRAM mode (INT8 + offload)'
        (Ctrl 'Tier3Desc').Text  = 'INT8 with --lowvram, unload-when-idle, stems on the CPU · 6–8 GB GPUs'
        Set-SizeLabel 'Tier3Size' $inst.ComfyInt8 4.0
        (Ctrl 'Tier3Rec').Visibility = 'Collapsed'

        $RadTier1.IsChecked = ($script:SelectedComfy -eq 'bf16')
        $RadTier2.IsChecked = ($script:SelectedComfy -eq 'int8')
        $RadTier3.IsChecked = ($script:SelectedComfy -eq 'lowvram')

        $ChkFibo.IsEnabled = $true
        (Ctrl 'DescFibo').Text = 'Photorealistic artwork · ComfyUI & 16 GB GPU (CC BY-NC)'
        $ChkVideos.IsEnabled = $true
        (Ctrl 'DescVideos').Text = 'A video for any take, made on this PC · ComfyUI & 16 GB GPU'
    }

    # Add-on size/installed badges
    $lyricsInst = if ($isCpp) { $inst.LyricsCpp } else { $inst.LyricsComfy }
    $lyricsGB   = if ($isCpp) { 6.1 } else { 8.0 }
    Set-SizeLabel 'SizeLyrics'   $lyricsInst    $lyricsGB
    Set-SizeLabel 'SizePictures' $inst.Pictures 8.2
    Set-SizeLabel 'SizeFibo'     $inst.Fibo     15.6
    Set-SizeLabel 'SizeVideos'   $inst.Videos   39.7
    Set-SizeLabel 'SizeLoras'    $inst.Loras    4.2
    Set-SizeLabel 'SizeVoices'         $inst.Voices         4.0
    Set-SizeLabel 'SizeVoiceRefineGAN' $inst.VoiceRefineGAN 0.66
    Set-SizeLabel 'SizeDemos'          $inst.Demos          1.7
    Set-SizeLabel 'SizeClickTrack' $inst.ClickTrack 0.076
    Set-SizeLabel 'SizeLyricSync'  $inst.LyricSync  1.2
    $rofInst = ($inst.RoformerBs -and $inst.RoformerMel)
    $rofGB   = if ($inst.RoformerBs -or $ChkVoices.IsChecked) { 0.87 } else { 1.48 }
    Set-SizeLabel 'SizeRoformer'   $rofInst $rofGB

    Update-DownloadTotal
}

# Free space on the drive a folder is on, in GB; -1 when it cannot be told (a network folder, say).
function Get-FreeGB([string]$Dir) {
    try { return ([System.IO.DriveInfo]::new([System.IO.Path]::GetPathRoot($Dir))).AvailableFreeSpace / 1e9 } catch { return -1 }
}

function Update-DownloadTotal {
    if ($script:CurrentPage -ne 2) { return }
    $isCpp = [bool]$RadCpp.IsChecked
    $dir   = $TxtInstallDir.Text
    $inst  = Get-InstalledFlags $dir
    $total = 0.0
    if (-not $Updating) {
        $total += if ($isCpp) { 3.5 } else { 7.2 }
    }
    if ($isCpp) {
        if ($RadTier1.IsChecked -and -not $inst.CppBf16) { $total += 7.2 }
        elseif ($RadTier2.IsChecked -and -not $inst.CppQ8) { $total += 3.8 }
        elseif ($RadTier3.IsChecked -and -not $inst.CppQ6) { $total += 2.9 }
        elseif ($RadTier4.IsChecked -and -not $inst.CppQ5) { $total += 2.6 }
    } else {
        if ($RadTier1.IsChecked -and -not $inst.ComfyBf16) { $total += 7.8 }
        elseif (($RadTier2.IsChecked -or $RadTier3.IsChecked) -and -not $inst.ComfyInt8) { $total += 4.0 }
    }
    if ($ChkLyrics.IsChecked)   { if (-not $(if ($isCpp) { $inst.LyricsCpp } else { $inst.LyricsComfy })) { $total += $(if ($isCpp) { 6.1 } else { 8.0 }) } }
    if ($ChkPictures.IsChecked) { if (-not $inst.Pictures) { $total += 8.2 } }
    if ($ChkFibo.IsChecked)     { if (-not $inst.Fibo)     { $total += 15.6 } }
    if ($ChkVideos.IsChecked)   { if (-not $inst.Videos)   { $total += 39.7 } }
    if ($ChkLoras.IsChecked)    { if (-not $inst.Loras)    { $total += 4.2 } }
    if ($ChkVoices.IsChecked)         { if (-not $inst.Voices)         { $total += 4.0 } }
    if ($ChkVoiceRefineGAN.IsChecked) { if (-not $inst.VoiceRefineGAN) { $total += 0.66 } }
    if ($ChkDemos.IsChecked)          { if (-not $inst.Demos)          { $total += 1.7 } }
    if ($ChkClickTrack.IsChecked) { if (-not $inst.ClickTrack) { $total += 0.076 } }
    if ($ChkLyricSync.IsChecked)  { if (-not $inst.LyricSync)  { $total += 1.2 } }
    if ($ChkRoformer.IsChecked)   {
        if (-not $inst.RoformerBs -and -not $ChkVoices.IsChecked) { $total += 0.61 }
        if (-not $inst.RoformerMel) { $total += 0.87 }
    }
    Set-SizeLabel 'SizeRoformer' ($inst.RoformerBs -and $inst.RoformerMel) $(if ($inst.RoformerBs -or $ChkVoices.IsChecked) { 0.87 } else { 1.48 })

    $engineLabel = if ($isCpp) { 'yue2.cpp' } else { 'ComfyUI' }
    if ($total -le 0.05) {
        (Ctrl 'FooterPrimaryText').Text = "Estimated download: app update only (< 50 MB)"
    } else {
        (Ctrl 'FooterPrimaryText').Text = ("Estimated download: about {0} ({1})" -f (Format-GB $total), $engineLabel)
    }
    # Said here, before the download starts: setup.ps1 checks it again and stops when there is not enough.
    $free = Get-FreeGB $dir
    $room = $total + $(if ($Updating) { 16 } elseif ($isCpp) { 12.5 } else { 9 })
    $short = $free -ge 0 -and $free -lt $room
    $note = Ctrl 'FooterSecondaryText'
    $note.Text = if ($short) {
        "{0} does not have enough room: about {1:N0} GB is needed, {2:N0} GB is free." -f [System.IO.Path]::GetPathRoot($dir).TrimEnd('\'), $room, $free
    } else { 'Existing models are reused; interrupted downloads resume automatically.' }
    $note.Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString($(if ($short) { '#fbbf24' } else { '#9b9ba8' }))
}

function Show-Page([int]$Page) {
    $script:CurrentPage = $Page
    $PageWelcome.Visibility = if ($Page -eq 1) { 'Visible' } else { 'Collapsed' }
    $PageSetup.Visibility   = if ($Page -eq 2) { 'Visible' } else { 'Collapsed' }
    $PageInstall.Visibility = if ($Page -eq 3) { 'Visible' } else { 'Collapsed' }
    $PageDone.Visibility    = if ($Page -eq 4) { 'Visible' } else { 'Collapsed' }
    Update-StepPills
    (Ctrl 'FooterSecondaryText').Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString('#9b9ba8')

    switch ($Page) {
        1 {
            $BtnBack.Visibility   = 'Collapsed'
            $BtnCancel.Visibility = 'Visible'
            $BtnNext.Visibility   = 'Visible'
            $BtnNext.Content      = 'Next →'
            $BtnNext.IsEnabled    = [bool]$ChkAcceptTerms.IsChecked
            (Ctrl 'FooterPrimaryText').Text   = if ($Updating) { "Updating $AppName $OldVersion → $Version" } else { "Per-user install — no administrator prompt needed" }
            (Ctrl 'FooterSecondaryText').Text = if ($Updating) { "Your library, settings, LoRAs and models are preserved." } else { "Installs into your local user AppData folder." }
        }
        2 {
            $BtnBack.Visibility   = 'Visible'
            $BtnCancel.Visibility = 'Visible'
            $BtnNext.Visibility   = 'Visible'
            $BtnNext.Content      = if ($Updating) { 'Update Now' } else { 'Install Now' }
            $BtnNext.IsEnabled    = $true
            Refresh-SetupPage
        }
        3 {
            $BtnBack.Visibility   = 'Collapsed'
            $BtnCancel.Visibility = 'Visible'
            $BtnNext.Visibility   = 'Collapsed'
            $BtnCancel.IsEnabled  = $true
            (Ctrl 'FooterPrimaryText').Text   = if ($Updating) { "Updating $AppName..." } else { "Installing $AppName..." }
            (Ctrl 'FooterSecondaryText').Text = "Please keep this window open until setup finishes."
        }
        4 {
            $BtnBack.Visibility   = 'Collapsed'
            $BtnCancel.Visibility = 'Collapsed'
            $BtnNext.Visibility   = 'Visible'
            $BtnNext.Content      = 'Finish'
            $BtnNext.IsEnabled    = $true
            (Ctrl 'FooterPrimaryText').Text   = "$AppName $Version installed successfully"
            (Ctrl 'FooterSecondaryText').Text = $TxtInstallDir.Text
        }
    }
}

# ------------------------------------------------------------------- install runner
function Create-Shortcut([string]$ShortcutPath, [string]$TargetPath, [string]$Arguments = '', [string]$IconPath = '', [string]$WorkDir = '') {
    $wsh = New-Object -ComObject WScript.Shell
    $sc = $wsh.CreateShortcut($ShortcutPath)
    $sc.TargetPath = $TargetPath
    if ($Arguments) { $sc.Arguments = $Arguments }
    if ($IconPath)  { $sc.IconLocation = $IconPath }
    if ($WorkDir)   { $sc.WorkingDirectory = $WorkDir }
    $sc.Save()
}

function Copy-PayloadFiles([string]$DestDir) {
    New-Item -ItemType Directory -Force -Path $DestDir | Out-Null
    # Stop stray processes inside DestDir (same list as installer.nsi), plus any orphaned curl.exe targeting DestDir
    $names = @('Yeufonic.exe','python.exe','pythonw.exe','ffmpeg.exe','ffprobe.exe','fluidsynth.exe','yue-server.exe','ollama.exe','sd-server.exe')
    try {
        Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object {
            ($_.ExecutablePath -and $_.ExecutablePath.StartsWith($DestDir, [StringComparison]::OrdinalIgnoreCase) -and ($names -contains $_.Name)) -or
            ($_.Name -ieq 'curl.exe' -and $_.CommandLine -and ($_.CommandLine.IndexOf($DestDir, [StringComparison]::OrdinalIgnoreCase) -ge 0))
        } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    } catch {}

    $studioDest = Join-Path $DestDir 'studio'
    if (Test-Path $studioDest) { Remove-Item -Recurse -Force $studioDest }
    Copy-Item -Recurse -Force (Join-Path $PayloadDir 'studio') $studioDest
    foreach ($f in @('setup.ps1','launcher.py','Yeufonic.exe','yeufonic.ico','LICENSE.md','THIRD_PARTY_NOTICES.md','terms.txt','Uninstall.exe')) {
        $src = Join-Path $PayloadDir $f
        if (Test-Path $src) { Copy-Item -Force $src (Join-Path $DestDir $f) }
    }

    if ($TestManifest) {
        $ini = Join-Path $DestDir 'settings.ini'
        if (-not (Test-Path $ini)) { Set-Content -Path $ini -Value "[yue2]`r`nupdate_manifest = $TestManifest" -Encoding UTF8 }
    }

    # Registry entries (identical to installer.nsi)
    Set-RegStr   $RegSoft   'InstallDir'      $DestDir
    Set-RegStr   $RegUninst 'DisplayName'     $AppName
    Set-RegStr   $RegUninst 'DisplayVersion'  $Version
    Set-RegStr   $RegUninst 'Publisher'       'Yeufonic'
    Set-RegStr   $RegUninst 'DisplayIcon'     (Join-Path $DestDir 'yeufonic.ico')
    Set-RegStr   $RegUninst 'InstallLocation' $DestDir
    Set-RegStr   $RegUninst 'UninstallString' ('"' + (Join-Path $DestDir 'Uninstall.exe') + '"')
    Set-RegStr   $RegUninst 'URLInfoAbout'    'https://yeufonic.com'
    Set-RegDword $RegUninst 'NoModify'        1
    Set-RegDword $RegUninst 'NoRepair'        1
    Set-RegDword $RegUninst 'EstimatedSize'   36000000

    if ($Legacy) {
        Remove-Item -Path $LegacyRegUn   -Recurse -Force -ErrorAction SilentlyContinue
        Remove-Item -Path $LegacyRegSoft -Recurse -Force -ErrorAction SilentlyContinue
        Remove-Item -Path (Join-Path $DestDir 'yue2studio.ico') -Force -ErrorAction SilentlyContinue
    }
}

function Create-AppShortcuts([string]$DestDir) {
    $smPrograms = [Environment]::GetFolderPath('Programs')
    $desktop    = [Environment]::GetFolderPath('Desktop')
    $smDir      = Join-Path $smPrograms $AppName
    New-Item -ItemType Directory -Force -Path $smDir | Out-Null
    if ($Legacy) {
        Remove-Item -Force (Join-Path $desktop "$LegacyAppName.lnk") -ErrorAction SilentlyContinue
        Remove-Item -Recurse -Force (Join-Path $smPrograms $LegacyAppName) -ErrorAction SilentlyContinue
    }
    $ico = Join-Path $DestDir 'yeufonic.ico'
    $ps  = Join-Path $env:WINDIR 'System32\WindowsPowerShell\v1.0\powershell.exe'
    Create-Shortcut (Join-Path $smDir "$AppName.lnk") (Join-Path $DestDir 'Yeufonic.exe') '' $ico $DestDir
    Create-Shortcut (Join-Path $smDir "$AppName (with console).lnk") (Join-Path $DestDir 'venv\Scripts\python.exe') ('"' + (Join-Path $DestDir 'launcher.py') + '" --console') $ico $DestDir
    Create-Shortcut (Join-Path $smDir "Repair $AppName.lnk") $ps ('-NoProfile -ExecutionPolicy Bypass -File "' + (Join-Path $DestDir 'setup.ps1') + '" -InstallDir "' + $DestDir + '"') $ico $DestDir
    Create-Shortcut (Join-Path $smDir "Uninstall $AppName.lnk") (Join-Path $DestDir 'Uninstall.exe') '' $ico $DestDir
    Create-Shortcut (Join-Path $desktop "$AppName.lnk") (Join-Path $DestDir 'Yeufonic.exe') '' $ico $DestDir
}

function Start-Installation {
    $destDir = $TxtInstallDir.Text
    # Check if Yeufonic.exe is running
    if ((Get-RunningYeufonic $destDir) -gt 0) {
        (Ctrl 'RunningBanner').Visibility = 'Visible'
        Set-Progress 2 'Waiting for Yeufonic to close...' 'Quit Yeufonic from its system tray icon, then click Retry.'
        return
    }
    (Ctrl 'RunningBanner').Visibility = 'Collapsed'
    $script:IsInstalling    = $true
    $script:InstallFailed   = $false
    $script:InstallSuccess  = $false
    $script:ProgressPct     = 0.0
    $script:CurrentDownload = ''
    (Ctrl 'BtnOpenLog').Visibility = 'Collapsed'
    (Ctrl 'InstallTitleText').Text = if ($Updating) { "Updating $AppName to $Version..." } else { "Installing $AppName $Version..." }
    (Ctrl 'InstallTitleText').Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString('#ffffff')
    $LogBox.Clear()
    Set-Progress 5 'Copying application files...' "Destination: $destDir"
    Append-Log "Copying $AppName $Version files to $destDir..."

    try {
        Copy-PayloadFiles $destDir
    } catch {
        $script:IsInstalling  = $false
        $script:InstallFailed = $true
        Append-Log "ERROR copying files: $_"
        (Ctrl 'InstallTitleText').Text = 'Installation stopped'
        (Ctrl 'InstallTitleText').Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString('#f87171')
        (Ctrl 'InstallStepText').Text = "Could not copy files: $_"
        $BtnNext.Content = 'Retry'
        $BtnNext.Visibility = 'Visible'
        $BtnNext.IsEnabled = $true
        return
    }

    # Build setup.ps1 arguments & persist choices in registry
    $isCpp = [bool]$RadCpp.IsChecked
    $argsList = New-Object System.Collections.Generic.List[string]
    $argsList.Add('-NoProfile')
    $argsList.Add('-ExecutionPolicy')
    $argsList.Add('Bypass')
    $argsList.Add('-File')
    $argsList.Add('"' + (Join-Path $destDir 'setup.ps1') + '"')
    $argsList.Add('-InstallDir')
    $argsList.Add('"' + $destDir + '"')

    if ($isCpp) {
        $argsList.Add('-Engine'); $argsList.Add('yue2cpp')
        Set-RegStr $RegSoft 'Engine' 'yue2cpp'
        if ($RadTier4.IsChecked) {
            $argsList.Add('-CppModel'); $argsList.Add('q5'); $argsList.Add('-LowVram')
            Set-RegDword $RegSoft 'CppFullModel' 0; Set-RegDword $RegSoft 'LowVram' 1
        } elseif ($RadTier3.IsChecked) {
            $argsList.Add('-CppModel'); $argsList.Add('q6')
            Set-RegDword $RegSoft 'CppFullModel' 0; Set-RegDword $RegSoft 'LowVram' 0
        } elseif ($RadTier1.IsChecked) {
            $argsList.Add('-CppModel'); $argsList.Add('bf16')
            Set-RegDword $RegSoft 'CppFullModel' 1; Set-RegDword $RegSoft 'LowVram' 0
        } else {
            $argsList.Add('-CppModel'); $argsList.Add('q8')
            Set-RegDword $RegSoft 'CppFullModel' 0; Set-RegDword $RegSoft 'LowVram' 0
        }
    } else {
        $argsList.Add('-Engine'); $argsList.Add('comfyui')
        Set-RegStr $RegSoft 'Engine' 'comfyui'
        if ($RadTier3.IsChecked) {
            $argsList.Add('-Int8'); $argsList.Add('-LowVram')
            Set-RegDword $RegSoft 'SmallModel' 1; Set-RegDword $RegSoft 'LowVram' 1
        } elseif ($RadTier2.IsChecked) {
            $argsList.Add('-Int8'); $argsList.Add('-NoLowVram')
            Set-RegDword $RegSoft 'SmallModel' 1; Set-RegDword $RegSoft 'LowVram' 0
        } else {
            $argsList.Add('-NoLowVram')    # takes the low-VRAM preset back out, if it was chosen before
            Set-RegDword $RegSoft 'SmallModel' 0; Set-RegDword $RegSoft 'LowVram' 0
        }
    }

    if ($ChkLyrics.IsChecked)   { Set-RegDword $RegSoft 'Lyrics' 1 } else { $argsList.Add('-NoLyrics'); Set-RegDword $RegSoft 'Lyrics' 0 }
    if ($ChkPictures.IsChecked) { $argsList.Add('-Pictures'); Set-RegDword $RegSoft 'Pictures' 1 } else { Set-RegDword $RegSoft 'Pictures' 0 }
    if ($ChkFibo.IsChecked)     { $argsList.Add('-Fibo');     Set-RegDword $RegSoft 'Fibo' 1 }     else { Set-RegDword $RegSoft 'Fibo' 0 }
    if ($ChkVideos.IsChecked)   { $argsList.Add('-Videos');   Set-RegDword $RegSoft 'Videos' 1 }   else { Set-RegDword $RegSoft 'Videos' 0 }
    if ($ChkLoras.IsChecked)    { $argsList.Add('-Loras');    Set-RegDword $RegSoft 'Loras' 1 }    else { Set-RegDword $RegSoft 'Loras' 0 }
    if ($ChkVoices.IsChecked)         { $argsList.Add('-Voices');         Set-RegDword $RegSoft 'Voices' 1 }         else { Set-RegDword $RegSoft 'Voices' 0 }
    if ($ChkVoiceRefineGAN.IsChecked) { $argsList.Add('-VoiceRefineGAN'); Set-RegDword $RegSoft 'VoiceRefineGAN' 1 } else { Set-RegDword $RegSoft 'VoiceRefineGAN' 0 }
    if ($ChkDemos.IsChecked)          { $argsList.Add('-Demos');          Set-RegDword $RegSoft 'Demos' 1 }          else { Set-RegDword $RegSoft 'Demos' 0 }
    if ($ChkClickTrack.IsChecked) { $argsList.Add('-ClickTrack'); Set-RegDword $RegSoft 'ClickTrack' 1 } else { Set-RegDword $RegSoft 'ClickTrack' 0 }
    if ($ChkLyricSync.IsChecked)  { $argsList.Add('-LyricSync');  Set-RegDword $RegSoft 'LyricSync' 1 }  else { Set-RegDword $RegSoft 'LyricSync' 0 }
    if ($ChkRoformer.IsChecked)   { $argsList.Add('-Roformer');   Set-RegDword $RegSoft 'Roformer' 1 }   else { Set-RegDword $RegSoft 'Roformer' 0 }
    if ($SetupArgs) {
        foreach ($tok in ($SetupArgs -split '\s+' | Where-Object { $_ })) { $argsList.Add($tok) }
    }

    Set-Progress 10 'Starting setup...' 'Checking system requirements and fetching components...'
    $psExe = Join-Path $env:WINDIR 'System32\WindowsPowerShell\v1.0\powershell.exe'
    $script:SetupProcess = Start-SetupRunner $psExe ($argsList -join ' ')

    if ($script:PollTimer) { $script:PollTimer.Stop() }
    $timer = New-Object System.Windows.Threading.DispatcherTimer
    $timer.Interval = [TimeSpan]::FromMilliseconds(100)
    $script:PollTimer = $timer
    $timer.Add_Tick({
        $arrived = if ($script:SetupProcess) { Read-SetupLines $script:SetupProcess 250 } else { @() }
        foreach ($line in $arrived) {
            if (-not $line) { continue }
            $clean = [regex]::Replace($line, '\x1b\[[0-9;?]*[A-Za-z]', '')
            if (-not $clean.Trim()) { continue }
            if ($clean -match '^\s*[#O=\-\s]*(\d+(?:\.\d+)?)%\s*$') {
                $pct = $Matches[1]
                (Ctrl 'InstallDetailText').Text = if ($script:CurrentDownload) { "$($script:CurrentDownload) — $pct%" } else { "Downloading... $pct%" }
                continue
            }
            if ($clean -match '^\s*[#O=\-]+\s*$') {
                continue
            }
            if ($clean -match 'pulling\s+[0-9a-f]+.*?\b(\d+)%') {
                $pct = $Matches[1]
                (Ctrl 'InstallDetailText').Text = if ($script:CurrentDownload) { "$($script:CurrentDownload) — $pct%" } else { "Downloading... $pct%" }
                continue
            }
            Append-Log $clean
            if ($clean -match '^==\s*(.+)$') {
                $script:CurrentDownload = ''
                foreach ($m in $script:StepMap) {
                    if ($clean -match $m.Match) {
                        Set-Progress $m.Pct $m.Label ''
                        break
                    }
                }
            } elseif ($clean -match '^Downloading\s+(.+)$') {
                $script:CurrentDownload = $clean.Trim()
                (Ctrl 'InstallDetailText').Text = $script:CurrentDownload
            }
        }
        if ($script:SetupProcess -and (Test-SetupFinished $script:SetupProcess)) {
            $code = $script:SetupProcess.Proc.ExitCode
            $script:PollTimer.Stop()
            $script:IsInstalling = $false
            $script:SetupProcess = $null
            if ($code -eq 0) {
                Set-Progress 100 'Creating shortcuts...' 'Almost done!'
                try { Create-AppShortcuts $TxtInstallDir.Text } catch { Append-Log "Warning creating shortcuts: $_" }
                $script:InstallSuccess = $true
                $engName = if ($RadCpp.IsChecked) { 'yue2.cpp' } else { 'ComfyUI' }
                $tierName = if ($RadTier1.IsChecked) { (Ctrl 'Tier1Title').Text }
                            elseif ($RadTier2.IsChecked) { (Ctrl 'Tier2Title').Text }
                            elseif ($RadTier3.IsChecked) { (Ctrl 'Tier3Title').Text }
                            else { (Ctrl 'Tier4Title').Text }
                (Ctrl 'DoneTitleText').Text = if ($Updating) { "$AppName updated to $Version!" } else { "$AppName $Version is ready!" }
                (Ctrl 'DoneSubText').Text   = if ($Updating) { 'Your library, settings, LoRAs and models are as you left them.' } else { 'Shortcuts have been added to your Start Menu and Desktop.' }
                (Ctrl 'DoneSummaryEngine').Text = "Engine: $engName · $tierName"
                (Ctrl 'DoneSummaryPath').Text   = "Folder: $($TxtInstallDir.Text)"
                Show-Page 4
            } else {
                $script:InstallFailed = $true
                (Ctrl 'InstallTitleText').Text = 'Setup did not finish'
                (Ctrl 'InstallTitleText').Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString('#f87171')
                (Ctrl 'InstallStepText').Text = "setup.ps1 exited with code $code. Check the log below, then click Retry to resume."
                (Ctrl 'InstallDetailText').Text = "Log saved at: $(Join-Path $TxtInstallDir.Text 'logs\install.log')"
                (Ctrl 'BtnOpenLog').Visibility = 'Visible'
                $LogPanel.Visibility = 'Visible'
                $script:LogVisible = $true
                (Ctrl 'BtnToggleLog').Content = 'Hide install log ▴'
                $BtnNext.Content = 'Retry'
                $BtnNext.Visibility = 'Visible'
                $BtnNext.IsEnabled = $true
            }
        }
    })
    $timer.Start()
}

# ------------------------------------------------------------------- wire initial values
(Ctrl 'TermsBox').Text = $TermsContent
$TxtInstallDir.Text    = $InstallDir
if ($Updating) {
    $BtnBrowse.IsEnabled = $false
    $BtnBrowse.Visibility = 'Collapsed'
    (Ctrl 'FolderLabel').Text = 'INSTALL FOLDER (UPDATING IN PLACE)'
}

# Welcome banner copy
if ($Updating) {
    if ($Legacy) {
        (Ctrl 'WelcomeTitleText').Text = "$LegacyAppName is now $AppName"
        (Ctrl 'WelcomeSubText').Text   = "$LegacyAppName $OldVersion will be updated in place to $AppName $Version. Your library, settings and models are kept."
    } elseif ($OldVersion -eq $Version) {
        (Ctrl 'WelcomeTitleText').Text = "Reinstall or Modify $AppName $Version"
        (Ctrl 'WelcomeSubText').Text   = "$AppName $Version is already installed. Change engines, add components, or repair your install without losing your library."
    } else {
        (Ctrl 'WelcomeTitleText').Text = "Update $AppName ($OldVersion → $Version)"
        (Ctrl 'WelcomeSubText').Text   = "Only what has changed is downloaded. Your library, settings, LoRAs and models are kept."
    }
    $ChkAcceptTerms.IsChecked = $true
} else {
    (Ctrl 'WelcomeTitleText').Text = "Install $AppName $Version"
    if ((Test-Path (Join-Path $InstallDir 'models-kept')) -or (Test-Path (Join-Path $InstallDir 'data'))) {
        (Ctrl 'WelcomeSubText').Text = "Found your kept library/models in $InstallDir — this install picks them up automatically."
    }
}

# GPU banner copy
if ($Gpu.Found) {
    $vramStr = if ($Gpu.VramGB -gt 0) { "$($Gpu.VramGB) GB VRAM" } else { 'VRAM unknown' }
    (Ctrl 'GpuLineText').Text = "$($Gpu.Name)  ·  $vramStr"
    if ($Gpu.VramGB -gt 0 -and $Gpu.VramGB -le 5.5) {
        (Ctrl 'GpuHintText').Text  = 'We recommend yue2.cpp with Low-VRAM (Q5) mode for smooth 4 GB generation.'
        (Ctrl 'GpuBadgeText').Text = 'Low-VRAM Recommended'
    } elseif ($Gpu.VramGB -gt 0 -and $Gpu.VramGB -le 7.5) {
        (Ctrl 'GpuHintText').Text  = 'We recommend yue2.cpp with Compact (Q6) or Low-VRAM (Q5) mode for 6 GB GPUs.'
        (Ctrl 'GpuBadgeText').Text = '6 GB GPU Detected'
    } elseif ($Gpu.VramGB -gt 0 -and $Gpu.VramGB -le 11.5) {
        (Ctrl 'GpuHintText').Text  = 'We recommend yue2.cpp (Q8) for fast, low-memory runs, or ComfyUI (INT8) if you want LoRA training.'
        (Ctrl 'GpuBadgeText').Text = '8 GB GPU Detected'
    } else {
        (Ctrl 'GpuHintText').Text  = 'Great! Your GPU has plenty of VRAM for ComfyUI (Full BF16) including LoRA training.'
        (Ctrl 'GpuBadgeText').Text = 'Full Quality Ready'
    }
} else {
    (Ctrl 'GpuLineText').Text  = 'No NVIDIA GPU detected automatically'
    (Ctrl 'GpuHintText').Text  = 'YuE2 needs an NVIDIA RTX 30-series (or compatible CUDA) GPU. Setup will verify your driver.'
    (Ctrl 'GpuBadge').Background   = [Windows.Media.BrushConverter]::new().ConvertFromString('#2a1f10')
    (Ctrl 'GpuBadge').BorderBrush  = [Windows.Media.BrushConverter]::new().ConvertFromString('#b45309')
    (Ctrl 'GpuBadgeText').Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString('#fbbf24')
    (Ctrl 'GpuBadgeText').Text = 'Check Required'
}

# Initial component checkboxes
$initInst = Get-InstalledFlags $InstallDir
if ($Updating) {
    $ChkLyrics.IsChecked     = ($initInst.LyricsComfy -or $initInst.LyricsCpp -or ([int](Get-RegValue $PrevReg 'Lyrics' 1) -eq 1))
    $ChkPictures.IsChecked   = ($initInst.Pictures -or ([int](Get-RegValue $PrevReg 'Pictures' 0) -eq 1))
    $ChkFibo.IsChecked       = ($initInst.Fibo -or ([int](Get-RegValue $PrevReg 'Fibo' 0) -eq 1))
    $ChkVideos.IsChecked     = ($initInst.Videos -or ([int](Get-RegValue $PrevReg 'Videos' 0) -eq 1))
    $ChkLoras.IsChecked      = ($initInst.Loras -or ([int](Get-RegValue $PrevReg 'Loras' 0) -eq 1))
    $ChkVoices.IsChecked         = ($initInst.Voices -or ([int](Get-RegValue $PrevReg 'Voices' 1) -ne 0))
    $ChkVoiceRefineGAN.IsChecked = ($initInst.VoiceRefineGAN -or ([int](Get-RegValue $PrevReg 'VoiceRefineGAN' 1) -ne 0))
    $ChkDemos.IsChecked      = ($initInst.Demos -or ([int](Get-RegValue $PrevReg 'Demos' 1) -ne 0))
    $ChkClickTrack.IsChecked = ($initInst.ClickTrack -or ([int](Get-RegValue $PrevReg 'ClickTrack' 1) -ne 0))
    $ChkLyricSync.IsChecked  = ($initInst.LyricSync -or ([int](Get-RegValue $PrevReg 'LyricSync' 1) -ne 0))
    $ChkRoformer.IsChecked   = (($initInst.RoformerBs -and $initInst.RoformerMel) -or ([int](Get-RegValue $PrevReg 'Roformer' 0) -eq 1))
} else {
    $ChkLyrics.IsChecked     = $true
    $ChkPictures.IsChecked   = $false
    $ChkFibo.IsChecked       = $false
    $ChkVideos.IsChecked     = $false
    $ChkLoras.IsChecked      = $false
    $ChkVoices.IsChecked     = $true
    $ChkVoiceRefineGAN.IsChecked = $true
    $ChkDemos.IsChecked      = $true
    $ChkClickTrack.IsChecked = $true
    $ChkLyricSync.IsChecked  = $true
    $ChkRoformer.IsChecked   = $false
}

$RadComfy.IsChecked = ($InitEngine -ne 'yue2cpp')
$RadCpp.IsChecked   = ($InitEngine -eq 'yue2cpp')

# ------------------------------------------------------------------- event handlers
$BtnMin.Add_Click({ $Window.WindowState = 'Minimized' })

$cancelAction = {
    if ($script:IsInstalling -and $script:SetupProcess) {
        $ans = [Windows.MessageBox]::Show("Setup is currently running. Stop setup and close?", "$AppName Setup", 'YesNo', 'Warning')
        if ($ans -ne 'Yes') { return }
        Stop-SetupRunner $script:SetupProcess
    }
    $Window.DialogResult = $script:InstallSuccess
    $Window.Close()
}
$BtnClose.Add_Click($cancelAction)
$BtnCancel.Add_Click($cancelAction)

$ChkAcceptTerms.Add_Checked({   if ($script:CurrentPage -eq 1) { $BtnNext.IsEnabled = $true } })
$ChkAcceptTerms.Add_Unchecked({ if ($script:CurrentPage -eq 1) { $BtnNext.IsEnabled = $false } })

$RadComfy.Add_Checked({ Refresh-SetupPage })
$RadCpp.Add_Checked({   Refresh-SetupPage })

$tierChanged = {
    if ($RadCpp.IsChecked) {
        if ($RadTier1.IsChecked)     { $script:SelectedCpp = 'bf16' }
        elseif ($RadTier2.IsChecked) { $script:SelectedCpp = 'q8' }
        elseif ($RadTier3.IsChecked) { $script:SelectedCpp = 'q6' }
        elseif ($RadTier4.IsChecked) { $script:SelectedCpp = 'q5' }
    } else {
        if ($RadTier1.IsChecked)     { $script:SelectedComfy = 'bf16' }
        elseif ($RadTier2.IsChecked) { $script:SelectedComfy = 'int8' }
        elseif ($RadTier3.IsChecked) { $script:SelectedComfy = 'lowvram' }
    }
    Update-DownloadTotal
}
foreach ($r in @($RadTier1, $RadTier2, $RadTier3, $RadTier4)) { $r.Add_Checked($tierChanged) }
# What writes a video's story and draws its scenes is ticked with it, and can be unticked again (an external LLM can do both).
$ChkVideos.Add_Checked({ $ChkLyrics.IsChecked = $true; $ChkPictures.IsChecked = $true })
foreach ($c in @($ChkLyrics, $ChkPictures, $ChkFibo, $ChkVideos, $ChkLoras, $ChkVoices, $ChkVoiceRefineGAN, $ChkDemos, $ChkClickTrack, $ChkLyricSync, $ChkRoformer)) {
    $c.Add_Checked({ Update-DownloadTotal })
    $c.Add_Unchecked({ Update-DownloadTotal })
}

$BtnBrowse.Add_Click({
    $dlg = New-Object System.Windows.Forms.FolderBrowserDialog
    $dlg.Description = "Choose where to install $AppName"
    $dlg.SelectedPath = $TxtInstallDir.Text
    if ($dlg.ShowDialog() -eq 'OK' -and $dlg.SelectedPath) {
        $TxtInstallDir.Text = $dlg.SelectedPath
        Refresh-SetupPage
    }
})

$BtnBack.Add_Click({
    if ($script:CurrentPage -eq 2) { Show-Page 1 }
})

$BtnNext.Add_Click({
    if ($script:CurrentPage -eq 1) {
        Show-Page 2
    } elseif ($script:CurrentPage -eq 2) {
        Show-Page 3
        Start-Installation
    } elseif ($script:CurrentPage -eq 3 -and $script:InstallFailed) {
        $BtnNext.Visibility = 'Collapsed'
        Start-Installation
    } elseif ($script:CurrentPage -eq 4) {
        if ($ChkLaunchNow.IsChecked) {
            $lnk = Join-Path ([Environment]::GetFolderPath('Programs')) "$AppName\$AppName.lnk"
            if (Test-Path $lnk) { Start-Process $lnk }
            else {
                $exe = Join-Path $TxtInstallDir.Text 'Yeufonic.exe'
                if (Test-Path $exe) { Start-Process $exe }
            }
        }
        $Window.DialogResult = $true
        $Window.Close()
    }
})

(Ctrl 'BtnRetryClose').Add_Click({ Start-Installation })

(Ctrl 'BtnToggleLog').Add_Click({
    $script:LogVisible = -not $script:LogVisible
    $LogPanel.Visibility = if ($script:LogVisible) { 'Visible' } else { 'Collapsed' }
    (Ctrl 'BtnToggleLog').Content = if ($script:LogVisible) { 'Hide install log ▴' } else { 'Show install log ▾' }
})

(Ctrl 'BtnCopyLog').Add_Click({
    try {
        [Windows.Clipboard]::SetText($LogBox.Text)
        (Ctrl 'BtnCopyLog').Content = 'Copied!'
    } catch {}
})

(Ctrl 'BtnOpenLog').Add_Click({
    $logFile = Join-Path $TxtInstallDir.Text 'logs\install.log'
    if (Test-Path $logFile) { Start-Process notepad.exe $logFile }
})

# Bring cleanly to foreground when launched via nsExec
$Window.Add_ContentRendered({
    $Window.Topmost = $true
    $Window.Activate() | Out-Null
    $Window.Topmost = $false
})

$ProgressTrack.Add_SizeChanged({ if ($script:ProgressPct -gt 0) { Set-Progress $script:ProgressPct } })

$Window.Add_Closing({
    if ($script:IsInstalling -and $script:SetupProcess) {
        Stop-SetupRunner $script:SetupProcess
    }
})

$work = [Windows.SystemParameters]::WorkArea
$fitW = [math]::Floor($work.Width * 0.94)
$fitH = [math]::Floor($work.Height * 0.94)
$scale = [math]::Min(1.22, [math]::Min($fitW / 980.0, $fitH / 670.0))
$scale = [math]::Max(0.85, [math]::Round($scale, 2))
if ($UiScale) {
    $UiScale.ScaleX = $scale
    $UiScale.ScaleY = $scale
}
$chrome = [Windows.Shell.WindowChrome]::GetWindowChrome($Window)
if ($chrome) { $chrome.CaptionHeight = [math]::Round(52.0 * $scale) }
$Window.Width     = [math]::Min(1200.0, $fitW)
$Window.Height    = [math]::Min(820.0,  $fitH)
$Window.MinWidth  = [math]::Min([math]::Floor(900.0 * $scale), $Window.Width)
$Window.MinHeight = [math]::Min([math]::Floor(620.0 * $scale), $Window.Height)

Show-Page 1
$Window.ShowDialog() | Out-Null
if ($script:InstallSuccess) { exit 0 } else { exit 1 }
