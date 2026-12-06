# Security policy

## Supported versions

Security fixes are currently provided for the latest code on the `main` branch.
For tagged releases, update to the latest available release before reporting an issue.

## Reporting a vulnerability

Please do not report exploitable vulnerabilities in a public issue. Use
[GitHub's private vulnerability reporting](https://github.com/wikstrom-bjorn/tma/security/advisories/new).
If private reporting is unavailable, contact the maintainer through the GitHub profile
and include “TMA security report” in the message.

Include the affected version/commit, impact, and safe reproduction details. Do not
include real credentials, private source material, or another person's data.

## Data and provider boundaries

TMA stores maps, source copies, session state, and answer logs in the selected local
library. When a cloud provider is selected for a task, the task prompt may include
source text, learner answers, and conversation context. Review provider routing before
using sensitive material. Custom provider commands run as the current operating-system
user and can access that user's files and permissions.
