# Requirements matrix

## Purpose

Trace each Academy endpoint and checklist requirement to its implementation
and planned verification. "Implemented" means code exists, not that tests
have passed.

## Prerequisites

Use the Academy's Checkliste Django/DRF-Projekte and coderr API Endpoint
Dokumentation as the authoritative sources. Use frontend version 1.2.1.

## Implementation

| ID  | Method and path                                    | Implementation | Test module  |
| --- | -------------------------------------------------- | -------------- | ------------ |
| A01 | POST /api/registration/                            | users_app      | test_users   |
| A02 | POST /api/login/                                   | users_app      | test_users   |
| P01 | GET /api/profile/{pk}/                             | users_app      | test_users   |
| P02 | PATCH /api/profile/{pk}/                           | users_app      | test_users   |
| P03 | GET /api/profiles/business/                        | users_app      | test_users   |
| P04 | GET /api/profiles/customer/                        | users_app      | test_users   |
| O01 | GET /api/offers/                                   | offers_app     | test_offers  |
| O02 | POST /api/offers/                                  | offers_app     | test_offers  |
| O03 | GET /api/offers/{id}/                              | offers_app     | test_offers  |
| O04 | PATCH /api/offers/{id}/                            | offers_app     | test_offers  |
| O05 | DELETE /api/offers/{id}/                           | offers_app     | test_offers  |
| O06 | GET /api/offerdetails/{id}/                        | offers_app     | test_offers  |
| B01 | GET /api/orders/                                   | orders_app     | test_orders  |
| B02 | POST /api/orders/                                  | orders_app     | test_orders  |
| B03 | PATCH /api/orders/{id}/                            | orders_app     | test_orders  |
| B04 | GET /api/order-count/{business_user_id}/           | orders_app     | test_orders  |
| B05 | GET /api/completed-order-count/{business_user_id}/ | orders_app     | test_orders  |
| R01 | GET /api/reviews/                                  | reviews_app    | test_reviews |
| R02 | POST /api/reviews/                                 | reviews_app    | test_reviews |
| R03 | PATCH /api/reviews/{id}/                           | reviews_app    | test_reviews |
| R04 | DELETE /api/reviews/{id}/                          | reviews_app    | test_reviews |
| S01 | GET /api/base-info/                                | platform_app   | test_reviews |

All 22 original operations are also included in the Postman collection.
The review-requested administrative extension is tracked separately:

| ID | Method and path | Implementation | Test module |
| --- | --- | --- | --- |
| B06 | DELETE /api/orders/{id}/ | orders_app | test_order_deletion |

B06 requires an authenticated staff user with the orders_app.delete_order
permission. It is not available to ordinary marketplace participants.

| Checklist criterion                                 | Evidence / verification                                                  |
| --------------------------------------------------- | ------------------------------------------------------------------------ |
| All endpoints follow documentation                  | Endpoint matrix, API tests, Postman                                      |
| Academy PM tests >= 95% coverage                    | All official tests passed before review; exact coverage not reported                                                  |
| Single responsibility and <= 14-line methods        | Domain split and scripts/check_source.py                                 |
| No commented-out code or print statements           | scripts/check_source.py                                                  |
| PEP8 and documentation                              | Source check and Ruff config now require docstrings            |
| English README, setup and special features          | README.md                                                                |
| Backend-only GitHub repository                      | Main tree                                                                |
| Complete requirements.txt                           | Verified Linux versions; includes Ruff                                 |
| Database not committed                              | Ignored and removed from current main tree; historical commits unchanged |
| Project named core                                  | core/                                                                    |
| Meaningful app suffix                               | apps/\*\_app/; original labels preserved                                 |
| api/ packages per app                               | Domain structure under apps/                                             |
| Admin usable                                        | Registered models; admin deletion regression test added                      |
| PascalCase classes, snake_case fields               | models.py                                                                |
| Model `__str__`, relations and Meta                   | Explicit display names, ordering, relationships and constraints          |
| No business logic in models                         | Services, serializers and views                                          |
| ModelSerializer and explicit field lists            | Domain serializers                                                       |
| Appropriate generic views, ViewSets and permissions | ModelViewSet for offers, orders and reviews; explicit routes             |
| Per-app URLs and central routing                    | core/urls.py and apps/\*\_app/api/urls.py                                |
| Appropriate role/object permissions                 | Domain policies and common/api/permissions.py                            |
| Standard, third-party, local imports                | Ruff reported passing locally                                            |
| Correct HTTP status codes                           | Django/DRF API tests and Postman                                         |
| User's 400-line authored-source limit               | scripts/check_source.py                                                  |
| Unchanged Academy frontend                          | No frontend files in backend repository                                  |
| Postman workflow                                    | postman/                                                                 |
| Stable app labels and tables                        | tests/test_structure.py                                                  |

## Verification

Commit 2a3ec7b passed 50 local tests with 97% local coverage. The refactored
commit a711e1f passed 57 tests with 98% local coverage. The developer later
reported a clean Ruff check. The prior Postman run passed 160 assertions with no failures or errors.
The reviewer confirmed all official PM tests passed on 2026-12-14 before
requesting code-review changes. The exact official coverage is unknown.
The new review changes require a fresh local and Academy test run.

## Limitations and decisions

The duplicate-review documentation lists both 400 and 403; the implemented
choice is 400 for duplicate input, 403 for wrong roles or ownership.
The API returns 0 for an empty average rating. The offer list ignores
empty filter strings emitted by the supplied frontend, while malformed
nonempty values produce validation errors. The documented price filter
is applied to the offer's minimum package price.

Offer-list package URLs are relative to the API base (as in the list
example); single-offer package URLs are absolute (as in the detail example).
Missing profile images use null; uploaded_at is null until a file is uploaded.

The customer-profile list follows the documented response example despite
its broader prose description. Email uniqueness is not imposed because the
contract does not require it. Django password validators remain enabled.
Admin-only accounts are not marketplace accounts; public reads ignore
stale session tokens, while protected requests retain token enforcement.

## Academy code-review follow-up

| Review item | Implementation | Verification |
| --- | --- | --- |
| Standard order ViewSet and DELETE | ModelViewSet; staff permission; explicit route | test_order_deletion; manual Postman folder |
| Consistent review ViewSet | ModelViewSet with only documented actions | test_reviews |
| All five model display names and Meta options | models and 0002 migrations | test_structure; migration check |
| Missing docstrings | Domain, API, admin and test code; Ruff config | scripts/check_source.py; ruff check . |
| Ruff configuration | ruff.toml | ruff check . |
| Simplify shared constants | Offer domain owns package types and price precision | Existing API regression tests |
| Minimal Quickstart | Clone, environment, dependencies, migrate, runserver | README.md |

The source-check script remains an optional development tool, not a startup
requirement. Original generated migrations were not rewritten.
