# Why do some OpenDev changes draw so many review comments?

Of the 4,202 Gerrit reports closed in November 2026, **2,634 (62.7%) received no qualifying written feedback**. At the other extreme, the [42 most discussed reports](results/figures/concentration.csv) accounted for 2,034 of 7,550 comments (26.9%).

**Discussion volume tracked the number of patch sets more closely than the size of the final change.** Reviewers sometimes proposed a redesign, then returned to examine how the new approach handled failures. A single unresolved design choice could also keep several reviewers talking.

![Number of reports in each review comment range, from zero to 100 or more](results/figures/comment_ranges.png)

## Methods

We included 3,554 merged and 648 abandoned changes closed in November UTC. Each report represents one change. Each uploaded version is a patch set. A fixed classifier counted reviewer messages, inline comments and reviewer replies across the available history, including posts after closure. It excluded bots, author replies, votes alone and automated summaries. An approval without written feedback therefore counts as zero comments.

We kept all outliers and used Spearman’s rank correlation for H1 and H2. For H3, we compared comment counts strictly after the first completed Zuul check on patch set 1 using a two-sided Mann–Whitney test. We excluded 884 reports without that result from H3 only. All three tests used 99,999 permutations.

## What the full month shows

| Hypothesis | Result | What the difference looks like |
|---|---|---|
| [H1 · Larger changes](results/h1/size_groups.csv) | Weak positive association, ρ = 0.234 | Mean comments rose from 0.47 for 0–9 lines to 4.92 for 200+. Every group's median was zero. |
| [H2 · More patch sets](results/h2/patch_set_groups.csv) | Moderate positive association, ρ = 0.448 | With one patch set, 21.4% received feedback. With five or more, 70.5% did and the median reached three comments. |
| [H3 · Initial CI failure](results/h3/mann_whitney.csv) | Small rank-biserial effect, +0.062 (p = 0.00214) | After failure, 41.7% received feedback versus 36.6% after success, about five extra reports per hundred. Both medians were zero. |

## What kept reviewers talking?

Changes of 50–99 lines and 200+ lines were about equally likely to receive feedback (45.9% and 46.5%). The difference was [how long the discussions ran](results/h1/sensitivity_groups.csv). Among reports with feedback, those groups averaged 3.79 and 10.57 comments respectively.

**Similar size, different decisions.** In the same StarlingX project, [416 lines of test fixtures](https://review.opendev.org/c/starlingx/openstack-armada-app/+/1012567/comment/19dea437_fbf71462/) drew five comments, mostly about stale references and wording. A [417-line failover change](https://review.opendev.org/c/starlingx/openstack-armada-app/+/1014016/comment/77434999_a045402d/) drew 65. A reviewer spotted that deployment could report success even if a background task failed. The author [confirmed moving the work into a Helm job](https://review.opendev.org/c/starlingx/openstack-armada-app/+/1014016/comment/5eb77b9f_5533c4d2/) and later [tested a host registration conflict](https://review.opendev.org/c/starlingx/openstack-armada-app/+/1014016/comment/dd11d55d_7e299b32/).

Two details matter when interpreting those counts. We measured insertions plus deletions on the final patch set, so feedback could already have changed its size. The 65 posts also include [comments repeated after a rebase](https://review.opendev.org/c/starlingx/openstack-armada-app/+/1014016/comment/0f4ae38f_1cf5e233/).

**One decision, many replies.** Nova’s [cross-cell live migration proposal](https://review.opendev.org/c/openstack/nova-specs/+/1008081) received 241 comments, including 128 reviewer replies. Reviewers [debated how to fall back during an incident](https://review.opendev.org/c/openstack/nova-specs/+/1008081/comment/563cd281_0c04b4e1/) without changing migration behavior for the entire deployment. Comment counts measure conversation volume. Several posts can address the same concern.

## Where the explanation falls short

**Revisions can happen without feedback.** Of 7,786 revisions with clear timing, [57.6% had no prior qualifying feedback](results/h2/timing_summary.csv). Only 21.2% followed a new comment since the preceding upload. On [StarlingX’s shared build cache](https://review.opendev.org/c/starlingx/root/+/1004042), Gerrit recorded 18 rebases among 19 revisions and no qualifying comments. Timing alone cannot tell us what prompted an upload.

![Revisions grouped by whether reviewers commented before the upload, later or never](results/h2/revision_feedback.png)

**A comment after failure can concern something else.** Of 2,166 comments after an initial failure, 1,753 (80.9%) followed a later successful check. On [Nova 1012318](https://review.opendev.org/c/openstack/nova/+/1012318/comment/c0bfa890_c888bb87/), a reviewer explicitly connected an unused import to the failed PEP8 job. On [StarlingX 1014218](https://review.opendev.org/c/starlingx/config/+/1014218/comment/eee4e94c_c716d5dc/), reviewers discussed conflicting configuration options after a rerun passed. A successful rerun alone cannot diagnose the original failure.

These cases illustrate possible explanations. Project practices, time available for review and classification errors can all affect the counts. A long discussion can reflect careful debate over a single consequential decision.
