# Submission review, 8 December 2026

## Scope

The D: working copy contains the integrated NestJS and Next.js application. An automated comparison found that all 104 mandatory requirements and 11 workbook bonuses match the supplied workbook. All 115 traceability entries point to existing implementation and verification files. The current integrated OpenAPI contract has 151 operations. The original Milestone 1 report covers its earlier 148-operation contract. The register tracks individual requirements; one passing request can cover only part of a requirement. [Requirement register](../requirements/TRACEABILITY.md)

## Clean installation and application tests

The verification used a separate D: directory, a clean install from each lockfile, Node 22.23.5, newly generated localhost certificates and a disposable MongoDB 8.2.6 replica set. Both projects passed TypeScript checks and production builds. Backend ESLint passed. The dependency audit identified two advisories for the installed Mongoose package. Updating the pin from 9.12.1 to 9.12.2 resolved them. After a clean install of the updated lockfile, all 64 backend tests passed, including successful requests for all 151 documented operations. Both production dependency audits reported zero known findings on 8 December.

All 23 Edge browser tests passed on the patched backend with zero failures, skips or retries. They covered guest and authenticated journeys, flights, rooms, tickets, community and itinerary flows, staff workspaces, and responsive layouts. [Machine-readable December results](evidence/acceptance-2026-12-08.json)

## Live services and bonuses

The local website served its public API address and sandbox publishable key over HTTPS. The API confirmed a live Atlas connection, returned Cairo airport and public journal data, and required authentication for the staff directory. Stripe authenticated the sandbox account and returned successful refunds for the three previously recorded test cases. The December audit used read-only Stripe requests. [Live results](evidence/live-checks-2026-12-08.json)

FXRatesAPI returned successful USD rates for all seven supported currencies, with a provider timestamp of 7 December 2026 at 23:59 UTC.

All 11 workbook bonuses have implementation and recorded passing workflows for email verification, password recovery, notification email, flight changes, seat selection, hotel replies, linked bookings, itinerary PDF downloads, blog attachments, analytics and favourites. Fresh checks passed nine focused integration tests and delivered verification, password-reset and notification messages to a disposable local SMTP inbox. Stripe still reported the earlier USD 5 fare increase as successful and the USD 7 reduction as refunded. The complete set was exercised in November. Round-trip changes currently replace both segments together. [Bonus checks by requirement](../milestone-1/BONUS_VERIFICATION.md) · [November integrated results](evidence/acceptance-2026-11-25.json)

## Public hosting

The Render Blueprint passed the provider's published schema. The hosted entry point was tested locally behind an HTTPS proxy using a fresh replica set, production reference and administrator seeds, and a dedicated test account. The homepage, public configuration, Swagger and airport data loaded. The API required authentication for staff access and returned the expected administrator identity through a secure session. The hosting readiness endpoint returned 200 while connected and 503 after the database stopped. Public HTTPS deployment, external webhook delivery, persistent hosted uploads and hosted role walkthroughs still require a hosting account and actual hosted environment. The owner chose to keep this version on D:. [Cloud setup and acceptance steps](CLOUD_DEMO.md)

## Submission and student review

The latest published Milestone 2 feature-branch commit checked was `271c88b`; its backend and frontend GitHub Actions passed. The latest D: changes were tested locally. The student retains responsibility for reviewing AI-assisted changes, explaining the implementation and completing the release workflow. Prior personal Swagger use is recorded in the Milestone 1 approval record. This audit was carried out by Codex. [Feature branch](https://github.com/stevenraouf/SoftwareProject_1/tree/feature/milestone-2-frontend) · [Milestone 1 student record](../milestone-1/STUDENT_APPROVAL_AND_TEST_RECORD.md)
