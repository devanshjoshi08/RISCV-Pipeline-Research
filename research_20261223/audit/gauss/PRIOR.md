# Prior art follow-up

[Hu et al., Remark 3](https://arxiv.org/pdf/2505.03983#page=5) already hold a clean-state estimate across speculative DDPM steps. [De Bortoli et al., Appendix B](https://arxiv.org/pdf/2501.05370#page=18) reuse the previous verified network evaluation. [Accelerating Speculative Diffusions, §3.3](https://arxiv.org/pdf/2606.13426#page=8) applies prior-evaluation recycling to the frozen score. This test shows that the choice of state estimate matters in this implementation. It does not support a novelty claim from combining these ideas.
