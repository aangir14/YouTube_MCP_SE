---
title: "Project licence decision"
author: "Aangir Doshi"
date: 2026-11-19
type: decision-record
status: active
srs_ids:
  - "L-1"
  - "L-2"
  - "L-3"
  - "L-4"
  - "L-5"
  - "L-6"
sources:
  - "https://opensource.org/licenses/MIT"
  - "https://www.apache.org/licenses/LICENSE-2.0"
  - "https://developers.google.com/youtube/terms/developer-policies"
  - "FocusList_SRS_Condensed.docx Section 6.3 & Appendix C"
evidence:
  - "brain/log.md#project-delivery"
uncertainty:
  - "Package metadata lists MIT; root licence and team approval are not in the record."
updated: "2026-12-04"
---

# Project licence decision

The completed licence record describes the actual repository state: the package
lists MIT, while a root licence file and team licence approval are not recorded.
Earlier research considered MIT and Apache 2.0.

Keep the final decision here and the exact notices in
[the licence record](../../docs/licenses/README.md). That record links the
licences of the libraries used. Preserve the notices for any third-party code
included in a release.

Using YouTube data also requires following its API terms. Use official API access
and keep the non-endorsement notice in the README and user guide. Do not claim
that Google or YouTube sponsors FocusList.

Sources considered: [MIT](https://opensource.org/licenses/MIT),
[Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0) and
[YouTube policies](https://developers.google.com/youtube/terms/developer-policies).
No final licence approval is recorded by this note.

[SRS](../../FocusList_SRS_Condensed.docx) ·
[delivery record and open decision](../log.md#project-delivery)
