    predTags[3][0] ^= ((IN_predHistory[31:12]==IN_predHistory[19:0]) & IN_predHistory[0]);
    writeTags[3][0] ^= ((IN_writeHistory[31:12]==IN_writeHistory[19:0]) & IN_writeHistory[0]);
    predTags[3][1] ^= IN_predHistory[26] ^ tc_pred_view[3][26];
    writeTags[3][1] ^= IN_writeHistory[26] ^ tc_write_view[3][26];
