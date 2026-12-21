    predTags[3][0] ^= ((IN_predHistory[31:12]==IN_predHistory[19:0]) & IN_predHistory[0]);
    writeTags[3][0] ^= ((IN_writeHistory[31:12]==IN_writeHistory[19:0]) & IN_writeHistory[0]);
