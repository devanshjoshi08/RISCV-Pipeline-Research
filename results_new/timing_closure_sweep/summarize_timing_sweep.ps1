[CmdletBinding()]
param([string]$OutputDir = $PSScriptRoot)

$ErrorActionPreference = 'Stop'
$culture = [Globalization.CultureInfo]::InvariantCulture
$runsPath = Join-Path $OutputDir 'timing_runs.csv'
$rows = @(Import-Csv -LiteralPath $runsPath)
$periods = @(7.50, 8.00, 8.25, 8.50, 8.75, 9.00, 9.25, 9.50, 10.00)
$runLabels = @('default', 'explore', 'wlblock')

function Num([object]$Value) { [double]::Parse([string]$Value, $culture) }
function Fmt([double]$Value, [int]$Digits = 3) { $Value.ToString("F$Digits", $culture) }
function Mean($Values) { ($Values | Measure-Object -Average).Average }
function Minimum($Values) { ($Values | Measure-Object -Minimum).Minimum }
function Maximum($Values) { ($Values | Measure-Object -Maximum).Maximum }

if ($rows.Count -ne 162) { throw "Expected 162 rows; found $($rows.Count)." }
$keys = @($rows | ForEach-Object { "$($_.stage)|$($_.design)|$($_.clock_period_ns)|$($_.run_label)" })
if (@($keys | Group-Object | Where-Object Count -ne 1).Count) { throw 'Duplicate timing-run keys found.' }
if (@($rows | Where-Object { $_.status -ne 'success' -or $_.route_complete -ne 'true' }).Count) {
    throw 'One or more rows are not successful, fully routed implementations.'
}
if (@($rows | Where-Object { $_.tool_version -ne '2024.2' -or $_.part -ne 'xc7a35tcpg236-1' }).Count) {
    throw 'Tool or part mismatch in timing data.'
}
foreach ($stage in 6, 7, 8) {
    foreach ($period in $periods) {
        foreach ($run in $runLabels) {
            $baseline = @($rows | Where-Object { $_.stage -eq $stage -and (Num $_.clock_period_ns) -eq $period -and $_.run_label -eq $run -and $_.design -eq 'baseline' })
            $sgf = @($rows | Where-Object { $_.stage -eq $stage -and (Num $_.clock_period_ns) -eq $period -and $_.run_label -eq $run -and $_.design -eq 'sgf' })
            if ($baseline.Count -ne 1 -or $sgf.Count -ne 1) { throw "Missing matched pair: $stage/$period/$run" }
            if ($baseline.place_directive -ne $sgf.place_directive -or $baseline.route_directive -ne $sgf.route_directive) {
                throw "Directive mismatch: $stage/$period/$run"
            }
        }
    }
}

$summary = foreach ($stage in 6, 7, 8) {
    foreach ($design in 'baseline', 'sgf') {
        foreach ($period in $periods) {
            $group = @($rows | Where-Object { $_.stage -eq $stage -and $_.design -eq $design -and (Num $_.clock_period_ns) -eq $period })
            $passed = @($group | Where-Object timing_closed -eq 'true').Count
            [pscustomobject][ordered]@{
                stage = $stage
                design = $design
                clock_period_ns = Fmt $period 2
                target_frequency_mhz = Fmt (1000.0 / $period) 6
                closed_runs = $passed
                total_runs = $group.Count
                pass_rate_pct = Fmt (100.0 * $passed / $group.Count) 2
                setup_wns_mean_ns = Fmt (Mean $group.setup_wns_ns)
                setup_wns_min_ns = Fmt (Minimum $group.setup_wns_ns)
                setup_wns_max_ns = Fmt (Maximum $group.setup_wns_ns)
                hold_wns_mean_ns = Fmt (Mean $group.hold_wns_ns)
                hold_wns_min_ns = Fmt (Minimum $group.hold_wns_ns)
                hold_wns_max_ns = Fmt (Maximum $group.hold_wns_ns)
                luts_mean = Fmt (Mean $group.luts) 2
                ffs_mean = Fmt (Mean $group.ffs) 2
                dsps_mean = Fmt (Mean $group.dsps) 2
                bram_tiles_mean = Fmt (Mean $group.bram_tiles) 2
            }
        }
    }
}
$summary | Export-Csv -LiteralPath (Join-Path $OutputDir 'timing_summary.csv') -NoTypeInformation -Encoding utf8

$closureByStage = foreach ($stage in 6, 7, 8) {
    $designResult = @{}
    foreach ($design in 'baseline', 'sgf') {
        $allPassPeriods = @($summary | Where-Object {
            $_.stage -eq $stage -and $_.design -eq $design -and [int]$_.closed_runs -eq 3
        } | ForEach-Object { Num $_.clock_period_ns })
        $shortest = if ($allPassPeriods.Count) { Minimum $allPassPeriods } else { [double]::NaN }
        $frequency = if ([double]::IsNaN($shortest)) { [double]::NaN } else { 1000.0 / $shortest }
        $directiveFrequencies = foreach ($run in $runLabels) {
            $closedPeriods = @($rows | Where-Object {
                $_.stage -eq $stage -and $_.design -eq $design -and $_.run_label -eq $run -and $_.timing_closed -eq 'true'
            } | ForEach-Object { Num $_.clock_period_ns })
            if ($closedPeriods.Count) { 1000.0 / (Minimum $closedPeriods) }
        }
        $variation = if (@($directiveFrequencies).Count -gt 1) { (Maximum $directiveFrequencies) - (Minimum $directiveFrequencies) } else { 0.0 }
        $designResult[$design] = [pscustomobject]@{
            period = $shortest; frequency = $frequency
            directive_frequencies = @($directiveFrequencies); variation = $variation
        }
    }
    $frequencyDeltaPct = if ([double]::IsNaN($designResult.baseline.frequency) -or [double]::IsNaN($designResult.sgf.frequency)) {
        [double]::NaN
    } else {
        100.0 * ($designResult.sgf.frequency - $designResult.baseline.frequency) / $designResult.baseline.frequency
    }
    $pairedDeltas = foreach ($run in $runLabels) {
        $b = @($rows | Where-Object { $_.stage -eq $stage -and $_.design -eq 'baseline' -and $_.run_label -eq $run -and $_.timing_closed -eq 'true' } | ForEach-Object { Num $_.clock_period_ns })
        $s = @($rows | Where-Object { $_.stage -eq $stage -and $_.design -eq 'sgf' -and $_.run_label -eq $run -and $_.timing_closed -eq 'true' } | ForEach-Object { Num $_.clock_period_ns })
        if ($b.Count -and $s.Count) { (1000.0 / (Minimum $s)) - (1000.0 / (Minimum $b)) }
    }
    $meanPenalty = if (@($pairedDeltas).Count) { Mean $pairedDeltas } else { [double]::NaN }
    $variationLimit = [Math]::Max($designResult.baseline.variation, $designResult.sgf.variation)
    $largerThanVariation = if ([double]::IsNaN($meanPenalty)) { 'N/A' } elseif ([Math]::Abs($meanPenalty) -gt $variationLimit) { 'yes' } else { 'no' }
    [pscustomobject]@{
        stage = $stage
        baseline = $designResult.baseline
        sgf = $designResult.sgf
        frequency_delta_pct = $frequencyDeltaPct
        mean_paired_frequency_delta_mhz = $meanPenalty
        implementation_variation_mhz = $variationLimit
        penalty_larger_than_variation = $largerThanVariation
    }
}

function DisplayNumber([double]$Value, [int]$Digits = 2) {
    if ([double]::IsNaN($Value)) { return 'N/A' }
    return Fmt $Value $Digits
}

$closureLines = foreach ($item in $closureByStage) {
    "| $($item.stage) | $(DisplayNumber $item.baseline.period 2) | $(DisplayNumber $item.baseline.frequency 3) | $(DisplayNumber $item.sgf.period 2) | $(DisplayNumber $item.sgf.frequency 3) | $(DisplayNumber $item.frequency_delta_pct 2)% | $(DisplayNumber $item.mean_paired_frequency_delta_mhz 3) | $(DisplayNumber $item.implementation_variation_mhz 3) | $($item.penalty_larger_than_variation) |"
}

$passSections = foreach ($stage in 6, 7, 8) {
    $lines = foreach ($period in $periods) {
        $b = $summary | Where-Object { $_.stage -eq $stage -and $_.design -eq 'baseline' -and (Num $_.clock_period_ns) -eq $period }
        $s = $summary | Where-Object { $_.stage -eq $stage -and $_.design -eq 'sgf' -and (Num $_.clock_period_ns) -eq $period }
        "| $(Fmt $period 2) | $(Fmt (1000.0 / $period) 3) | $($b.closed_runs)/3 ($($b.pass_rate_pct)%) | $($s.closed_runs)/3 ($($s.pass_rate_pct)%) | $($b.setup_wns_mean_ns) | $($s.setup_wns_mean_ns) |"
    }
    @"
### $stage-stage

| Period (ns) | Target MHz | Baseline pass rate | SGF pass rate | Baseline mean setup WNS (ns) | SGF mean setup WNS (ns) |
|---:|---:|---:|---:|---:|---:|
$($lines -join "`n")
"@
}

$report = @"
# Routed timing-closure sweep report

## Primary result

Closure requires both routed setup WNS >= 0 and routed hold WNS >= 0. A design's reported shortest closing period is the shortest tested period at which all three implementation directives close. Frequencies are exactly 1000 / period; they are not extrapolated from failed timing.

| Stages | Baseline shortest closing period (ns) | Baseline MHz | SGF shortest closing period (ns) | SGF MHz | SGF frequency difference | Mean matched directive delta (MHz) | Max implementation variation (MHz) | SGF penalty larger than variation? |
|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
$($closureLines -join "`n")

Implementation variation is the larger of the baseline and SGF ranges across the three directive-specific maximum closed frequencies. The SGF timing penalty is classified as larger only when the magnitude of the mean matched directive frequency delta exceeds that variation range.

## Pass rate at every tested period

$($passSections -join "`n")

## Reproducibility and validity

- Vivado 2024.2; part xc7a35tcpg236-1.
- 6-, 7-, and 8-stage baseline and SGF RTL from commit $($rows[0].commit).
- SGF CONF_FILTER=0, verified by the PowerShell driver before Vivado starts.
- Three matched implementation settings at each period: default, explore, and wlblock.
- Total successful, fully routed implementations: $($rows.Count)/162.
- Full run-level metrics, utilization, worst setup endpoints, and hold results are in timing_runs.csv; aggregates are in timing_summary.csv.
- Each design is synthesized once at 7.50 ns. Each directive creates one 7.50 ns opt_design/place_design checkpoint, and every tested period independently runs route_design from the same matched placement starting point.
- All 162 check_timing reports have zero no_clock, constant_clock, unconstrained_internal_endpoints, multiple_clock, loops, and latch_loops findings.
- This is an out-of-context internal clock-to-clock comparison. The top-level clock has no board-specific HD.CLK_SRC, and reset/debug ports intentionally have no I/O delays, so these results are not board-level I/O timing signoff.
"@
$report | Set-Content -LiteralPath (Join-Path $OutputDir 'timing_report.md') -Encoding utf8
Write-Host 'Generated timing_summary.csv and timing_report.md'
