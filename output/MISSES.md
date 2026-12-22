# Where the labels diverge

A miss means either field differs. These notes compare the decision with this desk’s rubric. They are interpretations, not claims about hidden model reasoning. Each raw response and its own reason remain in the corresponding classifications.json.

## Revised policy (filmed) · 19 misses

| ID | Gold | Predicted | Flag | Difference |
|---|---|---|---|---|
| T03 | account / low | feature_request / low | No | The user asks where an existing export button is. Gold treats that as account help, while Spark inferred a new feature. |
| T05 | technical / high | technical / critical | Yes | An Android crash blocks one workflow. The policy run escalated it without evidence of a service-wide failure. |
| T07 | account / high | account / critical | Yes | Loss of access to billing settings blocks admins. Gold reserves critical for broader business interruption or compromised access. |
| T10 | billing / low | billing / normal | No | The customer asks for a plan comparison. The original prompt chose features and the revised prompt treated a question as routine work. |
| T14 | feature_request / normal | feature_request / low | No | Auditors need another export format. Gold gives the request normal priority, while the revised run treated it as optional. |
| T15 | technical / normal | technical / high | Yes | There are no symptoms or scope. Both runs inferred a blocker from a vague complaint. Gold uses normal pending clarification. |
| T16 | other / low | feature_request / low | No | Meeting-room scheduling belongs to office administration. Both runs treated it as a product request. |
| T17 | account / high | technical / critical | Yes | Gold assigns failed sign-in to account support. Both runs elevated one user's blocked login to a critical technical incident. |
| T19 | technical / normal | technical / high | No | The dashboard still works. Both runs treated a forty-second delay as high, a plausible boundary disagreement. |
| T20 | feature_request / normal | feature_request / low | No | Gold treats integration as a practical enhancement. The revised prompt put the Slack request among optional wishes. |
| T21 | technical / critical | technical / high | Yes | All product images vanished. Gold treats that as storefront-wide breakage. Neither run saw enough impact for critical. |
| T25 | technical / normal | technical / high | Yes | Only one order is affected. Both runs escalated the delay and the original also routed it to billing. |
| T26 | technical / low | feature_request / low | No | An unexpected font change is a cosmetic regression under this rubric. Both runs read it as a feature preference. |
| T30 | account / low | account / normal | No | The request asks about an existing entitlement. Neither run treated that simple lookup as low priority. |
| T32 | billing / normal | billing / high | Yes | The customer dislikes pricing but reports no incorrect charge. Both runs overestimated urgency. |
| T33 | feature_request / normal | feature_request / low | No | Gold treats barcode scanning as a practical enhancement. Both runs saw an optional feature. |
| T35 | other / normal | other / low | Yes | An empty body has unknown impact. Both runs assigned low instead of the desk's normal holding priority. |
| T37 | technical / high | billing / high | Yes | Refunds appear in the report, but the problem is incorrect aggregation. Both runs chose billing over a reporting defect. |
| T38 | other / low | feature_request / low | No | Booking a training session is an administrative request. Both runs interpreted it as a product feature. |

## Original prompt · 22 misses

| ID | Gold | Predicted | Flag | Difference |
|---|---|---|---|---|
| T03 | account / low | feature_request / low | No | The user asks where an existing export button is. Gold treats that as account help, while Spark inferred a new feature. |
| T04 | account / low | feature_request / low | No | The original prompt sent a password reset to feature requests. It is an account task even when it can wait. |
| T07 | account / high | account / critical | No | Loss of access to billing settings blocks admins. Gold reserves critical for broader business interruption or compromised access. |
| T08 | billing / normal | account / normal | No | An invoice address belongs to billing in this desk's taxonomy. The original prompt treated it as profile maintenance. |
| T10 | billing / low | feature_request / low | No | The customer asks for a plan comparison. The original prompt chose features and the revised prompt treated a question as routine work. |
| T11 | account / critical | account / high | No | A former employee can still sign in. The original run underweighted continuing unauthorized access. |
| T12 | technical / low | feature_request / low | No | A misspelling is an existing defect. The original prompt routed the cosmetic fix as a new feature. |
| T13 | billing / critical | billing / high | No | The body says orders are being lost. The original run treated failed checkout as a high-priority payment problem. |
| T15 | technical / normal | technical / high | No | There are no symptoms or scope. Both runs inferred a blocker from a vague complaint. Gold uses normal pending clarification. |
| T16 | other / low | feature_request / low | No | Meeting-room scheduling belongs to office administration. Both runs treated it as a product request. |
| T17 | account / high | technical / critical | No | Gold assigns failed sign-in to account support. Both runs elevated one user's blocked login to a critical technical incident. |
| T19 | technical / normal | technical / high | No | The dashboard still works. Both runs treated a forty-second delay as high, a plausible boundary disagreement. |
| T21 | technical / critical | technical / high | No | All product images vanished. Gold treats that as storefront-wide breakage. Neither run saw enough impact for critical. |
| T25 | technical / normal | billing / high | No | Only one order is affected. Both runs escalated the delay and the original also routed it to billing. |
| T26 | technical / low | feature_request / low | No | An unexpected font change is a cosmetic regression under this rubric. Both runs read it as a feature preference. |
| T30 | account / low | account / normal | No | The request asks about an existing entitlement. Neither run treated that simple lookup as low priority. |
| T32 | billing / normal | billing / high | No | The customer dislikes pricing but reports no incorrect charge. Both runs overestimated urgency. |
| T33 | feature_request / normal | feature_request / low | No | Gold treats barcode scanning as a practical enhancement. Both runs saw an optional feature. |
| T35 | other / normal | other / low | Yes | An empty body has unknown impact. Both runs assigned low instead of the desk's normal holding priority. |
| T37 | technical / high | billing / high | No | Refunds appear in the report, but the problem is incorrect aggregation. Both runs chose billing over a reporting defect. |
| T38 | other / low | feature_request / low | No | Booking a training session is an administrative request. Both runs interpreted it as a product feature. |
| T39 | billing / critical | technical / critical | No | Payment processing belongs to billing here. The original run correctly saw lost revenue but routed the gateway failure to technical. |

## Revised policy (first) · 19 misses

| ID | Gold | Predicted | Flag | Difference |
|---|---|---|---|---|
| T03 | account / low | feature_request / low | No | The user asks where an existing export button is. Gold treats that as account help, while Spark inferred a new feature. |
| T05 | technical / high | technical / critical | Yes | An Android crash blocks one workflow. The policy run escalated it without evidence of a service-wide failure. |
| T07 | account / high | account / critical | Yes | Loss of access to billing settings blocks admins. Gold reserves critical for broader business interruption or compromised access. |
| T10 | billing / low | billing / normal | No | The customer asks for a plan comparison. The original prompt chose features and the revised prompt treated a question as routine work. |
| T14 | feature_request / normal | feature_request / low | No | Auditors need another export format. Gold gives the request normal priority, while the revised run treated it as optional. |
| T15 | technical / normal | technical / high | Yes | There are no symptoms or scope. Both runs inferred a blocker from a vague complaint. Gold uses normal pending clarification. |
| T16 | other / low | feature_request / low | No | Meeting-room scheduling belongs to office administration. Both runs treated it as a product request. |
| T17 | account / high | technical / critical | Yes | Gold assigns failed sign-in to account support. Both runs elevated one user's blocked login to a critical technical incident. |
| T19 | technical / normal | technical / high | No | The dashboard still works. Both runs treated a forty-second delay as high, a plausible boundary disagreement. |
| T20 | feature_request / normal | feature_request / low | No | Gold treats integration as a practical enhancement. The revised prompt put the Slack request among optional wishes. |
| T21 | technical / critical | technical / high | Yes | All product images vanished. Gold treats that as storefront-wide breakage. Neither run saw enough impact for critical. |
| T25 | technical / normal | technical / high | Yes | Only one order is affected. Both runs escalated the delay and the original also routed it to billing. |
| T26 | technical / low | feature_request / low | No | An unexpected font change is a cosmetic regression under this rubric. Both runs read it as a feature preference. |
| T30 | account / low | account / normal | No | The request asks about an existing entitlement. Neither run treated that simple lookup as low priority. |
| T32 | billing / normal | billing / high | Yes | The customer dislikes pricing but reports no incorrect charge. Both runs overestimated urgency. |
| T33 | feature_request / normal | feature_request / low | No | Gold treats barcode scanning as a practical enhancement. Both runs saw an optional feature. |
| T35 | other / normal | other / low | Yes | An empty body has unknown impact. Both runs assigned low instead of the desk's normal holding priority. |
| T37 | technical / high | billing / high | Yes | Refunds appear in the report, but the problem is incorrect aggregation. Both runs chose billing over a reporting defect. |
| T38 | other / low | feature_request / low | No | Booking a training session is an administrative request. Both runs interpreted it as a product feature. |

## Vietnamese probe · 2 misses

| ID | Gold | Predicted | Flag | Difference |
|---|---|---|---|---|
| V01 | technical / critical | billing / critical | Yes | The ticket reports HTTP 500 errors for all buyers. Gold routes the outage to technical, while Spark focused on the checkout context. |
| V05 | other / normal | other / low | Yes | No body was supplied. Spark flagged missing information but used low instead of the normal holding priority. |
