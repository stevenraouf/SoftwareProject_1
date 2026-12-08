# Deploy the AERIS evaluation demo

The optional cloud bonus requires a working public frontend and backend. The course evaluates that bonus on the deployed version. Record the public URL and tested commit after completing the checks below. This guide supplies the setup steps. [Course brief, §7.3](../../Objectives/GIU_2617_70_35615_2026-11-03T10_05_28.pdf)

## 1. Prepare the branch and database

Generate fresh database and administrator credentials for the hosted demo. Store them in the hosting dashboard's private environment settings.

1. Review the D: checkout. When you are ready to publish it, commit the intended changes and push `feature/milestone-2-frontend` to your GitHub repository. Open that branch on GitHub and confirm it includes both files linked here. Render builds the remote commit. [Blueprint](../../render.yaml) · [Hosted server](../../frontend/scripts/serve-hosted.mjs)
2. On your existing Atlas cluster, use a separate application database such as `aeris_public_demo`. Create a fresh database user with the `readWrite` role scoped to that database and restrict it to your chosen cluster. Obtain the cluster's driver URI, include the database name in its path, and percent-encode reserved characters in the password. Keep the URI and credentials in the hosting dashboard's environment settings. [Atlas database users](https://www.mongodb.com/docs/atlas/security-add-mongodb-users/)
3. Create or sign in to your own Render account and connect the project repository. Select **New → Blueprint**, choose `feature/milestone-2-frontend`, and select the root `render.yaml`. The blueprint requests **a paid Starter web service and a 1 GB persistent disk**. Review the price shown in your account before applying. [Render Dashboard](https://dashboard.render.com/) · [Blueprint setup](https://render.com/docs/infrastructure-as-code) · [Persistent disks](https://render.com/docs/disks)

## 2. Configure and start the service

| Render environment setting | Value for this demo |
| --- | --- |
| `MONGODB_URI` | The Atlas driver URI for the separate demo database. |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | A private demo administrator login with a fresh password. The seed creates the account on its first run. Change an existing account's password through the app. |
| `STRIPE_SECRET_KEY`, `NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY` | A matching `sk_test_` and `pk_test_` pair from one Stripe sandbox. Keep the secret key in the Render environment. |
| `JWT_SECRET` | Render generates this at initial creation. Keep it stable across restarts. |
| `PUBLIC_ORIGIN` | The default is Render's assigned HTTPS origin. Set this only when using a verified custom HTTPS domain. Use the origin alone, without an application path. |
| `STORAGE_PATH`, `ENABLE_JOBS` | The blueprint sets `/var/data/uploads` under the mounted disk and enables the inventory, refund, notification and FX workers. Keep a single instance for this setup. |

Once the service is created, open its **Connect → Outbound** tab. Add every displayed CIDR range to **Atlas → Database & Network Access → IP Access List**. If the initial seed started before Atlas accepted the ranges, wait for the Atlas change to apply and redeploy the same commit. [Render outbound addresses](https://render.com/docs/outbound-ip-addresses) · [Atlas IP access list](https://www.mongodb.com/docs/atlas/security/add-ip-address-to-list/)

Render builds both Node projects. Its pre-deploy command runs `cd backend && node dist/seed.js` for the official reference data and administrator. On startup Render terminates HTTPS and forwards HTTP to a single Node listener. That listener dispatches `/api/*` to NestJS and all frontend routes to Next.js. Both use the public HTTPS origin, so login cookies, CSRF requests, uploads, Swagger and email links work on one hostname. [Production seed](../../backend/src/seed.ts) · [Render web services](https://render.com/docs/web-services)

## 3. Connect external services

**Stripe sandbox.** Copy the exact public URL from the Render service. Open the same sandbox in Stripe and go to **Workbench → Webhooks → Create an event destination**. Select **Your account**, select snapshot events, and choose **Webhook endpoint**. Append `/api/payments/webhook` to the public origin. Subscribe to these six event types:

- `payment_intent.succeeded`, `payment_intent.payment_failed`, `payment_intent.canceled`
- `refund.created`, `refund.updated`, `refund.failed`

Reveal **this endpoint's** signing secret in Stripe, add it to Render as `STRIPE_WEBHOOK_SECRET`, and redeploy. Stripe delivers directly to this public endpoint. During the checkout test below, verify a successful HTTP delivery in Stripe's event log and the corresponding state change in AERIS. [Stripe Webhooks](https://docs.stripe.com/webhooks) · [Application event handler](../../backend/src/payments/payments.ts)

**Email bonuses.** Set `SMTP_HOST`, `SMTP_PORT`, `SMTP_SECURE`, `SMTP_USER`, `SMTP_PASSWORD` and `SMTP_FROM` for an SMTP relay with an approved sender. Use the relay's TLS settings, typically port 587 with `SMTP_SECURE=false` for STARTTLS or 465 with `SMTP_SECURE=true`. Enable `ENABLE_EMAIL_BONUS=true` and redeploy. Register with an inbox you control and follow the verification and recovery links there. Check that both open the public hostname. [Mail transport](../../backend/src/ops.ts) · [Render SMTP port availability](https://render.com/docs/free#other-limitations)

**Currency conversion.** The backend uses `https://api.fxratesapi.com/latest`. Add `FX_API_KEY` if required by your provider account. Open `/api/exchange-rates` and verify the date and rates. The administrator can refresh them through Swagger using `POST /api/admin/exchange-rates/refresh`. Check a budget in another supported currency. Booking settlement defaults to USD. [FXRatesAPI](https://fxratesapi.com/docs/endpoints/latest-exchange-rates) · [Rate cache](../../backend/src/ops.ts)

## 4. Populate and verify the public demo

First sign in as the seeded administrator. In the staff workspace create an airline, a hotel and one moderator for each. Sign in as each moderator, change the temporary password, and add future flights with cabins and bookable rooms with rates. Configure cancellation policies with a positive refund tier so the demo can exercise refunds. Register a separate traveler. Use synthetic passenger details for test bookings.

| Public check | Evidence to record |
| --- | --- |
| Hosting and integration | Open the HTTPS homepage from another device. Open `/api/docs`, read `/api/health` and confirm `database: true`. In the browser, verify `/aeris-config.js` points to this public origin's `/api`. The health flags indicate configuration. Real workflows verify each integration. |
| Guest and traveler | Search the seeded flights and stays as a guest. Sign in, select a seat, create a flight booking, accept policies and pay with a Stripe test card. Confirm the ticket and notification. Cancel and compare the refund with the Stripe sandbox. Repeat checkout for a hotel. Let an unpaid hold expire and check availability again. [Stripe test cards](https://docs.stripe.com/testing) |
| Planning and community | Create a budgeted itinerary, link a confirmed booking, export its PDF, publish and clone it, then attach a public itinerary to a blog post. Check likes, comments and favourites from another traveler. |
| Staff and data durability | Verify each moderator sees their own provider. Check flight manifests, hotel reservations, eligible review replies, admin moderation, audit logs and analytics. Upload a photo, redeploy, then open it again. Confirm the same records and photo remain accessible. |

Capture the public URL, remote commit, date, roles tested, outcomes and any failures. Keep screenshots free of passwords, cookies, signing secrets and personal data. Record a hosted check as passed only after observing it on that public URL.
