# This version of the hierarchical Verilog importer separates the pass-through
# effective[0] alias from the update_en[0] input. Repair this *one* known split.
set term [$block findBTerm {update_en[0]}]
set signal [$block findNet {update_en[0]}]
set alias [$term getNet]
puts "PRE [$term getName] -> [$alias getName] local loads [llength [$alias getITerms]] named signal loads [llength [$signal getITerms]]"
if {[$alias getName] eq {effective[0]}} {
    if {[llength [$alias getITerms]] != 0 || [llength [$alias getBTerms]] != 1 ||
        [llength [$signal getBTerms]] != 0 || [llength [$signal getITerms]] != 3} {
        error "unexpected alias structure"
    }
    $term disconnect
    $term connect $signal
    odb::dbNet_destroy $alias
}
if {[$term getNet] ne $signal} {error "lane 0 disconnected"}
puts "POST [$term getName] -> [[$term getNet] getName] local loads [llength [$signal getITerms]]"
foreach pin [$signal getITerms] {puts "lane0 pin [[$pin getInst] getName]/[[$pin getMTerm] getName]"}
