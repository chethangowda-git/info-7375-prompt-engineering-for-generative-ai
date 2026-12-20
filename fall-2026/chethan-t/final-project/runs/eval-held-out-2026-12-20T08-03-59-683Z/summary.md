# Evaluation: held-out (live claude -p), 2026-12-20T08:03:59.683Z

| | API Impact | grep baseline |
|---|---|---|
| found | 100.0% (17/17) | 100.0% (17/17) |
| false flags | 0.0% (0/17) | 60.5% (26/43) |
| mustNotTouch hits | 0 | 11 |
| refusals correct / wrong | 3 / 0 | — |
| fixed within budget | 100.0% (14/14) | — |

| case | expected | status | model calls | found | missed | false flags | refusals ok/wrong | grep found | grep false flags |
|---|---|---|---|---|---|---|---|---|---|
| 02-rename-order-totalcents | fix | ready | 3 | 3 | 0 | 0 | 0/0 | 3 | 0 |
| 04-rename-status-param | fix | ready | 1 | 1 | 0 | 0 | 0/0 | 1 | 12 |
| 06-rename-userlist-total | fix | ready | 2 | 2 | 0 | 0 | 0/0 | 2 | 3 |
| 07-rename-error-message | fix | ready | 3 | 2 | 0 | 0 | 0/0 | 2 | 3 |
| 10-rename-neworder-currency | fix | ready | 2 | 2 | 0 | 0 | 0/0 | 2 | 7 |
| 12-type-change-totalcents | refuse | blocked | 0 | 3 | 0 | 0 | 3/0 | 3 | 0 |
| 14-rename-enum-cancelled | fix | ready | 4 | 4 | 0 | 0 | 0/0 | 4 | 1 |
