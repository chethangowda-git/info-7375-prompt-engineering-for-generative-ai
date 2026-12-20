# Evaluation: dev (live claude -p), 2026-12-20T01:29:25.788Z

| | API Impact | grep baseline |
|---|---|---|
| found | 100.0% (13/13) | 100.0% (13/13) |
| false flags | 0.0% (0/13) | 50.0% (13/26) |
| mustNotTouch hits | 0 | 4 |
| refusals correct / wrong | 2 / 0 | — |
| fixed within budget | 100.0% (11/11) | — |

| case | expected | status | model calls | found | missed | false flags | refusals ok/wrong | grep found | grep false flags |
|---|---|---|---|---|---|---|---|---|---|
| 01-rename-user-fullname | fix | ready | 2 | 2 | 0 | 0 | 0/0 | 2 | 0 |
| 03-rename-orders-path | fix | ready | 1 | 1 | 0 | 0 | 0/0 | 1 | 10 |
| 05-rename-item-unitprice | fix | ready | 2 | 2 | 0 | 0 | 0/0 | 2 | 0 |
| 08-rename-fullname-and-email | fix | ready | 4 | 4 | 0 | 0 | 0/0 | 4 | 3 |
| 09-rename-order-placedat | fix | ready | 2 | 2 | 0 | 0 | 0/0 | 2 | 0 |
| 11-remove-user-role | refuse | blocked | 0 | 2 | 0 | 0 | 2/0 | 2 | 0 |
| 13-add-user-phone | no-change | ready | 0 | 0 | 0 | 0 | 0/0 | 0 | 0 |
