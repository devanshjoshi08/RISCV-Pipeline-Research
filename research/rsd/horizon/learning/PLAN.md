# Can the fallback learn confidence without relearning direction?

This is a preliminary training screen on existing exposed streams. Freeze the rule and rejection test before scoring it. Keep the tagged keys, table sizes, histories, provider choices and archived timing unchanged.

In this core the 2,048 two-bit bimodal counters train on every service, even when a tagged prediction wins. The base is asked to predict a different distribution, namely examples on which no tag wins. A covered example could still inform whether the current bias is reliable. Test whether letting those examples set the hysteresis bit alone helps the next uncovered prediction.

* **All** is the installed policy. Train the saturating base counter toward the actual outcome at every service.
* **Provider** trains it only on provider ID 0. This tests simple sample exclusion.
* **Hysteresis** is the sole candidate. When ID 0 wins, train normally. Otherwise write only the low bit to the actual outcome at the normal writeback edge, preserving the physical sign there. Covered examples can strengthen or weaken a bias but cannot reverse it at that write. The gate uses the provider recorded before loop selection.
* **Errors** is a selective training control. Train normally on ID 0 or when the tagged provider's saved pre-override vote was wrong. Use the saved bit as presented to the existing allocation logic on all training requests. This tests a simple alternative to using only the low bit.

Replay all 30 survival logs, starting each image from zero. The six exit-only images with native keys are primary. Use the other four routings as correlated sensitivity cases. Validate every regular base vote against the unmodified replay. Train at captured service times including nonregular requests. Read the pre-edge table at lookup, sample at the service edge, commit on the following edge with the native no-forwarding rule. Count only regular requests with provider zero and no selected loop override for changed directions. Use the independent Y selection events, including agreements. Hold all other regular directions fixed.

Retain Hysteresis for a live experiment only if, on exit, it reduces total regular errors by at least 1% relative to All, beats each of All, Provider and Errors on at least four images and still reduces pooled errors versus each when any one image is removed. Require a pooled reduction versus All in at least three of four sensitivity modes. Report ties, disadvantages, concentration by packet PC, affected reads and absolute error counts. No tuning, replacing the candidate with a control or dropping images. The cutoff is a screening choice. This replay cannot establish timing, novelty, closed-loop accuracy or generalization.
