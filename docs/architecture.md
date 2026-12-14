# Architecture

## Purpose

Describe the Django/DRF structure used to implement the documented Coderr
marketplace contract.

## Prerequisites

Read the README and the Academy endpoint documentation. The supplied frontend
version is 1.2.1; it is maintained separately.

## Implementation

| Module             | Responsibility                                                     |
| ------------------ | ------------------------------------------------------------------ |
| core/              | Settings, central routing, ASGI/WSGI                               |
| apps/              | Domain app packages; original Django labels retained               |
| common/            | Shared API fields, permission policies, filters and mixins        |
| apps/users_app/    | Django user profiles, registration, login and role checks          |
| apps/offers_app/   | Offers, three package tiers, filtering and nested writes           |
| apps/orders_app/   | Order snapshots, status changes, counts                            |
| apps/reviews_app/  | Provider reviews, rating and ownership validation                  |
| apps/platform_app/ | Public database aggregates                                         |
| tests              | Isolated DRF API contract tests                                    |

Each domain uses an api/ package for serializers, views, URLs, and
permissions/filters when relevant. Django models define stored data and
relationships; serializers validate and transform data; views orchestrate
HTTP; permissions enforce roles and ownership. Services isolate transactional
registration, nested offer writes and order creation.

The common package is not a Django app. OwnerPermission implements shared
ownership checks; ActionPermission combines domain-defined action/role rules.
ValidatedQueryFilter handles filter parsing; each domain supplies its own
serializer and ORM mapping. ListFiltersMixin limits filters to list actions.
Package types and price precision belong to the offer domain in its models.
The numeric price serializer is reused by order serialization.
The domain-specific serializers, permission classes and routes remain in
each app's api/ folder.

Moving the apps changes Python import paths, not their app labels, migration
identities or database tables. The original migrations remain unchanged.
The new migrations alter only model display names and ordering metadata.

### Data model

- Django User has one UserProfile (customer or business).
- User has many Offer records; every offer has one package for each of basic,
  standard and premium, with a unique offer/type database constraint.
- Order references a customer and business user, and stores the selected
  package values at purchase time. It does not depend on the mutable offer.
- Review references a business user and customer reviewer, with a unique
  business/reviewer constraint and a rating range check.
- Platform statistics are ORM aggregates; no duplicate counters are stored.

Price data is stored as Decimal and serialized numerically. A revision count
of -1 represents unlimited revisions; 0 represents no revisions. Profile
text fields are empty strings when unset. Images use local media storage and
the frontend supplies placeholders when they are absent.

### Access control

TokenAuthentication is the only DRF authentication method. Protected reads
require a valid token. Roles and object ownership are checked server-side;
the order creator, provider and purchased price are not trusted from the
client. Only the public base-info, registration, login and offer list are
public as specified. Public endpoints ignore an invalid or stale session
token; this does not relax authorization on protected endpoints. A Django
account without a marketplace profile is not eligible for marketplace login.

Orders and reviews use DRF ModelViewSet with explicit action-to-method URL
mappings. The original marketplace routes are preserved. Administrative
order deletion requires a staff token and Django's orders_app.delete_order
permission; the object-owner check is not substituted for that permission.

## Verification

Run the migrations check, Django system check and API tests in the README.
Inspect the URL table and exercise both user roles in the supplied frontend.

## Limitations and decisions

The project is a local learning backend, not a production marketplace.
No payment gateway or token-revocation endpoint is added because the
documented API does not include them. Demo credentials and DEBUG media
serving are for local use only. The order snapshot intentionally does not
store an offer foreign key, preserving completed order data after offer
deletion. Only authorized administrators can explicitly delete an order.
