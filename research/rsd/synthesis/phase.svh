    // E23. Inputs must satisfy 1 <= p, 2*p <= k, k+1 < w <= 30.
    // Synthesis ties w, k, p and policy to constants. Pattern doubling
    // expands the low p bits using only shifts and OR, including p=1.
    function automatic logic [29:0] phase_next(
        input logic [29:0] h, input logic y,
        input int w, input int k, input int p, input int policy
    );
        logic [29:0] mask, low, high, suffix, period_mask, age_mask;
        logic [29:0] old_pattern, new_pattern, decoded, shifted, age;
        logic rich, repeats;
        mask = 30'h3fffffff >> (30-w);
        low = mask >> 1;
        high = mask ^ low;
        suffix = mask >> (w-k);
        period_mask = mask >> (w-p);
        age_mask = low >> k;

        old_pattern = h & period_mask;
        old_pattern = old_pattern | (old_pattern << p);
        old_pattern = old_pattern | (old_pattern << (2*p));
        old_pattern = old_pattern | (old_pattern << (4*p));
        old_pattern = old_pattern | (old_pattern << (8*p));
        old_pattern = old_pattern | (old_pattern << (16*p));
        old_pattern = old_pattern & mask;
        rich = !(|((h ^ (h >> p)) & (suffix >> p))) &&
               !(|((h ^ old_pattern) & high));
        decoded = rich ? old_pattern : h;
        shifted = {decoded[28:0],y} & mask;
        repeats = !(|((shifted ^ (shifted >> p)) & (suffix >> p)));

        new_pattern = shifted & period_mask;
        new_pattern = new_pattern | (new_pattern << p);
        new_pattern = new_pattern | (new_pattern << (2*p));
        new_pattern = new_pattern | (new_pattern << (4*p));
        new_pattern = new_pattern | (new_pattern << (8*p));
        new_pattern = new_pattern | (new_pattern << (16*p));
        new_pattern = new_pattern & mask;

        age = ((h ^ old_pattern) >> k) & age_mask;
        if (policy == 3) age = 30'b0;
        else if (!rich) age = age_mask;
        else if (policy == 2 || (|age)) age = (age - 30'd1) & age_mask;

        if (policy == 0) phase_next = {h[28:0],y} & mask;
        else if (!repeats) phase_next = shifted;
        else if (shifted != new_pattern)
            phase_next = (shifted & low) | ((~new_pattern) & high);
        else phase_next = new_pattern ^ (age << k);
    endfunction
