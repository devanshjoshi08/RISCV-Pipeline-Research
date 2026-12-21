[CmdletBinding()]
param(
    [ValidateSet('PrepareOnly', 'Smoke', 'All')]
    [string]$Mode = 'All',
    [string]$Repo = '',
    [string]$VivadoBat = 'C:\Xilinx\Vivado\2024.2\bin\vivado.bat',
    [ValidateRange(1, 100)]
    [int]$MaxVivadoAttempts = 40
)

$ErrorActionPreference = 'Stop'
$OutRoot = $PSScriptRoot

if (-not $Repo) {
    $Repo = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
}
if (-not (Test-Path -LiteralPath (Join-Path $Repo '.git'))) {
    throw "Repository not found at $Repo. Pass -Repo with the checkout path."
}

function Add-SourceSet {
    param(
        [System.Collections.Generic.List[object]]$Rows,
        [int]$Stage,
        [string]$Design,
        [string]$Top,
        [string]$Predictor,
        [string[]]$Extras
    )
    $common = @(
        'rtl/pkg_riscv.sv', 'rtl/alu.sv', 'rtl/mdu.sv', 'rtl/control.sv',
        'rtl/branch_unit.sv', 'rtl/csr_unit.sv', 'rtl/regfile.sv',
        'rtl/imm_gen.sv', 'rtl/pc.sv', 'rtl/icache.sv', 'rtl/imem.sv',
        'rtl/dmem.sv', 'rtl/pipe_if_id.sv', 'rtl/pipe_id_ex.sv',
        'rtl/pipe_ex_mem.sv', 'rtl/pipe_mem_wb.sv', 'rtl/pipe_ex1_ex2.sv'
    )
    $ordered = @($common) + @("rtl/$Predictor") + @($Extras)
    for ($i = 0; $i -lt $ordered.Count; $i++) {
        $Rows.Add([pscustomobject]@{
            stage = $Stage; design = $Design; top = $Top
            ordinal = $i + 1; relative_path = $ordered[$i]
        })
    }
}

$rows = [System.Collections.Generic.List[object]]::new()
Add-SourceSet $rows 6 baseline rv32i_pipeline_top branch_predictor.sv @(
    'rtl/forwarding_unit.sv', 'rtl/hazard_unit.sv', 'rtl/rv32i_pipeline_top.sv'
)
Add-SourceSet $rows 6 sgf rv32i_pipeline_sgf_top branch_predictor_sgf.sv @(
    'rtl/forwarding_unit.sv', 'rtl/hazard_unit.sv', 'rtl/rv32i_pipeline_sgf_top.sv'
)
Add-SourceSet $rows 7 baseline rv32i_pipeline_7stage_top branch_predictor.sv @(
    'rtl_7stage/forwarding_unit.sv', 'rtl_7stage/hazard_unit.sv',
    'rtl_7stage/pipe_if1_if2.sv', 'rtl_7stage/rv32i_pipeline_7stage_top.sv'
)
Add-SourceSet $rows 7 sgf rv32i_pipeline_7stage_sgf_top branch_predictor_sgf.sv @(
    'rtl_7stage/forwarding_unit.sv', 'rtl_7stage/hazard_unit.sv',
    'rtl_7stage/pipe_if1_if2.sv', 'rtl_7stage/rv32i_pipeline_7stage_sgf_top.sv'
)
Add-SourceSet $rows 8 baseline rv32i_pipeline_8stage_top branch_predictor.sv @(
    'rtl_8stage/forwarding_unit.sv', 'rtl_8stage/hazard_unit.sv',
    'rtl_8stage/pipe_if1_if2.sv', 'rtl_8stage/pipe_mem1_mem2.sv',
    'rtl_8stage/rv32i_pipeline_8stage_top.sv'
)
Add-SourceSet $rows 8 sgf rv32i_pipeline_8stage_sgf_top branch_predictor_sgf.sv @(
    'rtl_8stage/forwarding_unit.sv', 'rtl_8stage/hazard_unit.sv',
    'rtl_8stage/pipe_if1_if2.sv', 'rtl_8stage/pipe_mem1_mem2.sv',
    'rtl_8stage/rv32i_pipeline_8stage_sgf_top.sv'
)

$required = @($rows.relative_path | Sort-Object -Unique)
$missing = @($required | Where-Object {
    -not (Test-Path -LiteralPath (Join-Path $Repo $_.Replace('/', [IO.Path]::DirectorySeparatorChar)) -PathType Leaf)
})
if ($missing.Count) { throw "Missing required sources:`n$($missing -join "`n")" }

$sgfSource = Get-Content -LiteralPath (Join-Path $Repo 'rtl\branch_predictor_sgf.sv') -Raw
if ($sgfSource -notmatch 'parameter\s+CONF_FILTER\s*=\s*0') {
    throw 'SGF CONF_FILTER is not set to the required default value 0.'
}

$membershipLines = @('stage' + "`t" + 'design' + "`t" + 'top' + "`t" + 'ordinal' + "`t" + 'relative_path')
$membershipLines += $rows | ForEach-Object {
    "{0}`t{1}`t{2}`t{3}`t{4}" -f $_.stage, $_.design, $_.top, $_.ordinal, $_.relative_path
}
[IO.File]::WriteAllLines((Join-Path $OutRoot 'source_membership.tsv'), $membershipLines, [Text.UTF8Encoding]::new($false))

$hashRows = foreach ($relative in $required | Sort-Object -Unique) {
    $full = Join-Path $Repo $relative.Replace('/', [IO.Path]::DirectorySeparatorChar)
    [pscustomobject]@{
        relative_path = $relative
        sha256 = (Get-FileHash -LiteralPath $full -Algorithm SHA256).Hash.ToLowerInvariant()
        bytes = (Get-Item -LiteralPath $full).Length
    }
}
$hashRows | Export-Csv -LiteralPath (Join-Path $OutRoot 'source_hashes.csv') -NoTypeInformation -Encoding utf8

$safeRepo = $Repo.Replace('\', '/')
$gitCommit = (& git -c "safe.directory=$safeRepo" -C $Repo rev-parse HEAD).Trim()
$gitStatus = ((& git -c "safe.directory=$safeRepo" -C $Repo status --short) -join [Environment]::NewLine)
if (-not $gitStatus) { $gitStatus = 'clean' }
[IO.File]::WriteAllText((Join-Path $OutRoot 'git_commit.txt'), $gitCommit, [Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllLines((Join-Path $OutRoot 'provenance.txt'), @(
    "prepared_utc=$([DateTime]::UtcNow.ToString('o'))"
    "repo=$Repo"
    "git_commit=$gitCommit"
    "git_status=$gitStatus"
    "os=$([Runtime.InteropServices.RuntimeInformation]::OSDescription)"
    'vivado=2024.2'
    'part=xc7a35tcpg236-1'
    'synthesis_clock_period_ns=7.50'
    'sweep_clock_periods_ns=7.50,8.00,8.25,8.50,8.75,9.00,9.25,9.50,10.00'
    'sgf_conf_filter=0'
    'runs_per_configuration=3'
), [Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllText((Join-Path $OutRoot 'sweep_clock.xdc'), "create_clock -period 7.50 -name clk [get_ports clk]`n", [Text.UTF8Encoding]::new($false))

Write-Host "Prepared timing sweep at $OutRoot"
if ($Mode -eq 'PrepareOnly') { return }
if (-not (Test-Path -LiteralPath $VivadoBat -PathType Leaf)) {
    throw "Vivado 2024.2 was not found at $VivadoBat. Pass -VivadoBat with its full path."
}

$outDrive = 'V:'
$repoDrive = 'R:'
if ((Test-Path "$outDrive\") -or (Test-Path "$repoDrive\")) {
    throw "Temporary drive letters $outDrive and/or $repoDrive are already in use."
}
& subst.exe $outDrive $OutRoot
if ($LASTEXITCODE -ne 0) { throw "Could not map $outDrive to $OutRoot" }
& subst.exe $repoDrive $Repo
if ($LASTEXITCODE -ne 0) {
    & subst.exe $outDrive /D
    throw "Could not map $repoDrive to $Repo"
}

Push-Location "$outDrive\"
try {
    $expected = if ($Mode -eq 'Smoke') { 1 } else { 162 }
    $csv = Join-Path $OutRoot 'timing_runs.csv'
    $attempt = 0
    while ($true) {
        $before = if (Test-Path -LiteralPath $csv) {
            @(Import-Csv -LiteralPath $csv | Where-Object status -eq success).Count
        } else { 0 }
        if ($before -ge $expected) { break }
        $attempt++
        if ($attempt -gt $MaxVivadoAttempts) {
            throw "Vivado did not finish after $MaxVivadoAttempts attempts ($before/$expected successful routes)."
        }
        $suffix = if ($Mode -eq 'All') { "all_attempt_{0:D2}" -f $attempt } else { $Mode.ToLowerInvariant() }
        Write-Host "Starting Vivado attempt $attempt with $before/$expected successful routes already recorded."
        & $VivadoBat -mode batch -source "$outDrive/timing_sweep.tcl" `
            -log "$outDrive/vivado_$suffix.log" `
            -journal "$outDrive/vivado_$suffix.jou" `
            -tclargs "$repoDrive/" "$outDrive/" $Mode
        $vivadoExit = $LASTEXITCODE
        $after = if (Test-Path -LiteralPath $csv) {
            @(Import-Csv -LiteralPath $csv | Where-Object status -eq success).Count
        } else { 0 }
        if ($vivadoExit -eq 0) { break }
        if ($Mode -ne 'All' -or $after -le $before) {
            throw "Vivado exited with code $vivadoExit without resumable progress. See vivado_$suffix.log"
        }
        Write-Warning "Vivado exited with code $vivadoExit after progressing from $before to $after routes; restarting from completed markers."
    }
}
finally {
    Pop-Location
    & subst.exe $repoDrive /D | Out-Null
    & subst.exe $outDrive /D | Out-Null
}

$expected = if ($Mode -eq 'Smoke') { 1 } else { 162 }
$csv = Join-Path $OutRoot 'timing_runs.csv'
$actual = if (Test-Path -LiteralPath $csv) { @(Import-Csv -LiteralPath $csv | Where-Object status -eq success).Count } else { 0 }
if ($actual -lt $expected) { throw "Only $actual/$expected successful timing runs were recorded." }
if ($Mode -eq 'All') { & (Join-Path $OutRoot 'summarize_timing_sweep.ps1') }
