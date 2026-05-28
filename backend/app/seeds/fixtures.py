"""50 incidentes fictícios realistas — usados como bootstrap do RAG."""

from dataclasses import dataclass

from app.domain.value_objects import Category, Severity


@dataclass(frozen=True)
class IncidentFixture:
    title: str
    description: str
    severity: Severity
    category: Category
    root_cause: str
    tags: tuple[str, ...]


FIXTURES: list[IncidentFixture] = [
    IncidentFixture(
        title="Stripe webhook receiver returning 504",
        description=(
            "Stripe webhooks for invoice.payment_succeeded started timing out at 504. "
            "Spike of 2k events queued in Stripe dashboard. No code deploy in the last 6h."
        ),
        severity=Severity.SEV1,
        category=Category.WEBHOOK,
        root_cause="Synchronous DB call inside webhook handler exceeded Stripe's 30s timeout under load.",
        tags=("stripe", "webhook", "timeout"),
    ),
    IncidentFixture(
        title="Shopify OAuth token expired in production",
        description=(
            "Sync job to Shopify failing 100% with 401 Unauthorized since 03:14 UTC. "
            "Token was last refreshed 39 days ago; Shopify access tokens have a 30-day TTL."
        ),
        severity=Severity.SEV2,
        category=Category.AUTH,
        root_cause="Refresh-token cron silently failed for 5 consecutive nights; alert was muted.",
        tags=("shopify", "oauth", "token", "expired"),
    ),
    IncidentFixture(
        title="Salesforce sync stuck on duplicate external_id",
        description=(
            "Hourly sync from CRM to Salesforce throwing DUPLICATE_VALUE on Account upsert. "
            "23 accounts blocked. Started after Salesforce admin renamed the External ID field."
        ),
        severity=Severity.SEV3,
        category=Category.INTEGRATION,
        root_cause="Salesforce admin removed the unique index on the External ID; multiple records collided.",
        tags=("salesforce", "crm", "sync"),
    ),
    IncidentFixture(
        title="Twilio SMS API rate limit hit",
        description=(
            "Outbound notifications failing with HTTP 429 for the last 20 minutes. "
            "Looks correlated with onboarding campaign that started at 10:00."
        ),
        severity=Severity.SEV2,
        category=Category.API,
        root_cause="Campaign sent 1.4k messages in 60s, exceeding Twilio per-account rate of 100 msg/s.",
        tags=("twilio", "sms", "rate-limit"),
    ),
    IncidentFixture(
        title="RabbitMQ consumer lag on billing.events queue",
        description=(
            "billing.events lag grew from 0 to 78k messages in 15 minutes. "
            "Consumer pods restarted twice with OOMKilled."
        ),
        severity=Severity.SEV2,
        category=Category.QUEUE,
        root_cause="Payload size grew after new field added; consumer memory limit not adjusted.",
        tags=("rabbitmq", "consumer", "lag", "oom"),
    ),
    IncidentFixture(
        title="Postgres connection pool exhausted",
        description=(
            "API returning 500s with 'too many connections'. pgbouncer shows 100/100 active. "
            "Began right after async export job started."
        ),
        severity=Severity.SEV1,
        category=Category.DATABASE,
        root_cause="Export job opened a connection per row instead of using batch cursor.",
        tags=("postgres", "pool", "pgbouncer"),
    ),
    IncidentFixture(
        title="HubSpot CRM sync silently dropping contacts",
        description=(
            "Daily reconciliation found 412 contacts present in HubSpot but missing locally. "
            "No errors in logs. Started ~3 weeks ago based on git bisect."
        ),
        severity=Severity.SEV3,
        category=Category.INTEGRATION,
        root_cause="Pagination loop broke on `paging.next.after = null` due to changed HubSpot response shape.",
        tags=("hubspot", "crm", "pagination"),
    ),
    IncidentFixture(
        title="Slack incoming webhook returns 404",
        description=(
            "Alerting to #ops-alerts stopped at 02:00. Webhook URL returns 404 from any caller."
        ),
        severity=Severity.SEV3,
        category=Category.WEBHOOK,
        root_cause="A team member revoked the webhook in Slack admin during a permissions cleanup.",
        tags=("slack", "webhook", "alerting"),
    ),
    IncidentFixture(
        title="Kafka rebalance storm in checkout consumer group",
        description=(
            "checkout-consumer group rebalanced 47 times in 10 minutes. "
            "Customers seeing duplicate order confirmation emails."
        ),
        severity=Severity.SEV1,
        category=Category.QUEUE,
        root_cause="Consumer's max.poll.interval too low; long-running handler triggered repeated rebalances.",
        tags=("kafka", "consumer-group", "rebalance"),
    ),
    IncidentFixture(
        title="GitHub Actions workflow runs queued for 4 hours",
        description=(
            "Backend CI not running for 4h. No errors in repo settings. "
            "Other repos in the org appear to run normally."
        ),
        severity=Severity.SEV3,
        category=Category.AUTOMATION,
        root_cause="Self-hosted runner pool ran out of capacity after 3 runners failed health checks.",
        tags=("github-actions", "ci", "runner"),
    ),
    IncidentFixture(
        title="JWT signature mismatch after key rotation",
        description=(
            "All API calls from mobile app returning 401 after the planned key rotation. "
            "Web client still works."
        ),
        severity=Severity.SEV1,
        category=Category.AUTH,
        root_cause="Mobile clients pinned to old JWKS endpoint; key rotation removed previous kid.",
        tags=("jwt", "auth", "rotation"),
    ),
    IncidentFixture(
        title="S3 PutObject failing with 403 from new region",
        description=(
            "After moving the worker to eu-west-3, uploads return 403 SignatureDoesNotMatch."
        ),
        severity=Severity.SEV3,
        category=Category.INFRA,
        root_cause="IAM policy condition restricted region to eu-west-1.",
        tags=("aws", "s3", "iam"),
    ),
    IncidentFixture(
        title="Datadog APM showing p99 spike on /search",
        description=(
            "/search endpoint p99 went from 250ms to 4.8s in 30 minutes. CPU is fine."
        ),
        severity=Severity.SEV2,
        category=Category.API,
        root_cause="Recent index dropped from search column; queries doing seq scan on 9M rows.",
        tags=("postgres", "performance", "index"),
    ),
    IncidentFixture(
        title="Email deliverability dropped to 62%",
        description=(
            "Transactional email open rate fine, but delivery rate dropped overnight. SES reports nothing."
        ),
        severity=Severity.SEV2,
        category=Category.INTEGRATION,
        root_cause="DKIM key rotation propagated; DNS still serving old key from CDN cache.",
        tags=("email", "ses", "dkim"),
    ),
    IncidentFixture(
        title="Cron job for nightly backup did not run",
        description=(
            "Backup file missing for 2 nights. Crontab unchanged. Container is up."
        ),
        severity=Severity.SEV2,
        category=Category.AUTOMATION,
        root_cause="Disk full on /tmp; cron job aborted before invoking pg_dump.",
        tags=("cron", "backup", "disk"),
    ),
    IncidentFixture(
        title="Auth0 rule blocking new sign-ups",
        description=(
            "Sign-up funnel dropped to 0 conversions in last hour. Existing users still log in."
        ),
        severity=Severity.SEV1,
        category=Category.AUTH,
        root_cause="A new Auth0 rule threw on a missing user_metadata key for new users.",
        tags=("auth0", "signup"),
    ),
    IncidentFixture(
        title="Cloudflare WAF blocking partner integration",
        description=(
            "Partner reports 403 from a specific endpoint after we enabled OWASP managed rules."
        ),
        severity=Severity.SEV3,
        category=Category.INTEGRATION,
        root_cause="Their payload triggered SQLi rule due to legitimate use of single quotes.",
        tags=("cloudflare", "waf", "partner"),
    ),
    IncidentFixture(
        title="Redis OOM triggering cache stampede",
        description=(
            "Redis evicted 60% of keys at 14:02; API DB load spiked. "
            "Cache hit rate dropped from 92% to 7%."
        ),
        severity=Severity.SEV1,
        category=Category.INFRA,
        root_cause="A debugging job loaded a 600MB dataset into Redis without TTL.",
        tags=("redis", "cache", "oom"),
    ),
    IncidentFixture(
        title="Zendesk ticket sync failing intermittently",
        description=(
            "Roughly 1 in 10 tickets created in Zendesk are not appearing in our DB."
        ),
        severity=Severity.SEV3,
        category=Category.INTEGRATION,
        root_cause="Zendesk webhook retries arriving out of order; idempotency key missing.",
        tags=("zendesk", "webhook", "idempotency"),
    ),
    IncidentFixture(
        title="GCP service account key compromised",
        description=(
            "GitHub secret-scanning alerted on a leaked SA key committed 11 days ago."
        ),
        severity=Severity.SEV2,
        category=Category.AUTH,
        root_cause="Developer committed a JSON key while debugging locally.",
        tags=("gcp", "secrets", "leak"),
    ),
    IncidentFixture(
        title="DNS resolution failing intermittently for internal hosts",
        description=(
            "Worker pods log 'no such host' bursts every ~30 minutes for internal-api.svc."
        ),
        severity=Severity.SEV2,
        category=Category.INFRA,
        root_cause="kube-dns single replica was OOM-restarting under load.",
        tags=("kubernetes", "dns"),
    ),
    IncidentFixture(
        title="Stripe Connect onboarding redirect loop",
        description=(
            "New merchants stuck in OAuth flow with Stripe Connect. Redirect bouncing 5 times."
        ),
        severity=Severity.SEV2,
        category=Category.AUTH,
        root_cause="OAuth callback URL changed after deploy; old URL still registered in Stripe.",
        tags=("stripe", "oauth", "redirect"),
    ),
    IncidentFixture(
        title="Bull queue jobs silently disappearing",
        description=(
            "Reports of jobs added via Bull never executing. Queue length is 0 but jobs marked failed."
        ),
        severity=Severity.SEV2,
        category=Category.QUEUE,
        root_cause="Bull's stalled-job detection killed long jobs that ran past `lockDuration`.",
        tags=("bull", "redis", "queue"),
    ),
    IncidentFixture(
        title="Mailgun bounce rate spiked after IP change",
        description=(
            "Bounces went from 0.4% to 8.6% in 24h. Mailgun re-IP happened yesterday."
        ),
        severity=Severity.SEV3,
        category=Category.INTEGRATION,
        root_cause="New IP not yet warmed up; recipients greylisted.",
        tags=("mailgun", "ip-warmup", "deliverability"),
    ),
    IncidentFixture(
        title="GraphQL N+1 in /dashboard query",
        description=(
            "Dashboard load time increased from 0.7s to 11s. Postgres showing 2.3k queries per request."
        ),
        severity=Severity.SEV2,
        category=Category.API,
        root_cause="DataLoader was removed during refactor; child resolvers query DB per parent row.",
        tags=("graphql", "n+1", "performance"),
    ),
    IncidentFixture(
        title="Celery beat schedule duplicating tasks",
        description=(
            "Daily report emails sent 3x today. No code changes; only deploy was infra."
        ),
        severity=Severity.SEV3,
        category=Category.AUTOMATION,
        root_cause="Two beat pods running after rollout — no leader election.",
        tags=("celery", "beat", "schedule"),
    ),
    IncidentFixture(
        title="WebSocket connections dropping after 60s",
        description=(
            "Real-time updates lost after 60s. Reconnect loop triggers reload."
        ),
        severity=Severity.SEV2,
        category=Category.API,
        root_cause="New ALB idle timeout of 60s; previous infra had 5min timeout.",
        tags=("websocket", "alb", "timeout"),
    ),
    IncidentFixture(
        title="ClickHouse insert failing on too many parts",
        description=(
            "Analytics ingest job failing: 'Too many parts (350)'. Throughput dropped to 0."
        ),
        severity=Severity.SEV2,
        category=Category.DATABASE,
        root_cause="Producer switched to per-event inserts; merges can't keep up.",
        tags=("clickhouse", "ingest"),
    ),
    IncidentFixture(
        title="PagerDuty integration not creating incidents",
        description=(
            "Alerts firing in Prometheus but PD shows nothing for 2h."
        ),
        severity=Severity.SEV2,
        category=Category.INTEGRATION,
        root_cause="PD integration key was rotated; Alertmanager config not updated.",
        tags=("pagerduty", "alerting"),
    ),
    IncidentFixture(
        title="Mobile build pipeline failing on iOS provisioning",
        description=(
            "iOS build broken since this morning. Cert appears valid in Apple Developer portal."
        ),
        severity=Severity.SEV3,
        category=Category.AUTOMATION,
        root_cause="Match repo's provisioning profiles were regenerated; cache invalidation needed.",
        tags=("ios", "fastlane", "match"),
    ),
    IncidentFixture(
        title="Database failover did not promote replica",
        description=(
            "Primary went down; replica did not auto-promote. Manual intervention needed."
        ),
        severity=Severity.SEV1,
        category=Category.DATABASE,
        root_cause="Patroni cluster lost quorum due to network partition; auto-failover blocked.",
        tags=("postgres", "ha", "patroni"),
    ),
    IncidentFixture(
        title="API gateway returning 502 from one AZ",
        description=(
            "Random 502s. Customers in us-east-1b affected more than 1a."
        ),
        severity=Severity.SEV2,
        category=Category.INFRA,
        root_cause="One target group instance unhealthy but ALB health checks misconfigured.",
        tags=("alb", "aws", "az"),
    ),
    IncidentFixture(
        title="Feature flag rollout broke billing for 2% of users",
        description=(
            "Users on new flag seeing wrong invoice totals. Rollback restored correct amounts."
        ),
        severity=Severity.SEV1,
        category=Category.AUTOMATION,
        root_cause="Tax-rounding code path under flag had off-by-one issue.",
        tags=("feature-flag", "billing"),
    ),
    IncidentFixture(
        title="Elasticsearch cluster yellow with unassigned shards",
        description=(
            "Search degraded; cluster yellow with 14 unassigned shards on logs-2026.05.*."
        ),
        severity=Severity.SEV3,
        category=Category.INFRA,
        root_cause="Disk watermark exceeded on 2 nodes; ES refused to allocate replicas.",
        tags=("elasticsearch", "disk"),
    ),
    IncidentFixture(
        title="OAuth callback CSRF state mismatch",
        description=(
            "20% of OAuth logins failing with 'invalid_state'. Issue worse in Safari."
        ),
        severity=Severity.SEV2,
        category=Category.AUTH,
        root_cause="SameSite=Lax cookie not persisting across cross-site redirect in Safari ITP.",
        tags=("oauth", "csrf", "safari"),
    ),
    IncidentFixture(
        title="Webhook signature verification rejecting valid payloads",
        description=(
            "Incoming GitHub webhooks rejected as 'invalid signature' after CDN change."
        ),
        severity=Severity.SEV3,
        category=Category.WEBHOOK,
        root_cause="CDN added gzip on the fly; signature verified against decoded body.",
        tags=("github", "webhook", "signature"),
    ),
    IncidentFixture(
        title="Kubernetes pod stuck in CrashLoopBackOff after deploy",
        description=(
            "Payments pod restarting; health check failing. Logs show 'no module named billing.v2'."
        ),
        severity=Severity.SEV1,
        category=Category.INFRA,
        root_cause="Helm chart pointed to old image tag; new code expected new module not present.",
        tags=("k8s", "deploy", "helm"),
    ),
    IncidentFixture(
        title="Pinecone index returning empty results",
        description=(
            "Semantic search returns 0 hits since 11:40. Embeddings appear correct in logs."
        ),
        severity=Severity.SEV2,
        category=Category.INTEGRATION,
        root_cause="Index was recreated with wrong dimension (1024 vs 1536), embeddings dropped silently.",
        tags=("pinecone", "vector"),
    ),
    IncidentFixture(
        title="Login latency p95 above 3s in EU",
        description=(
            "EU customers seeing 3.5s logins. US fine. No change in code."
        ),
        severity=Severity.SEV3,
        category=Category.API,
        root_cause="Auth service in single region; new EU traffic increased cross-region calls.",
        tags=("latency", "geo"),
    ),
    IncidentFixture(
        title="Notion API integration throwing 'archived block'",
        description=(
            "Sync job failing 22% of the time on Notion API."
        ),
        severity=Severity.SEV4,
        category=Category.INTEGRATION,
        root_cause="Sync didn't filter archived blocks added in last Notion API version.",
        tags=("notion", "api"),
    ),
    IncidentFixture(
        title="JIRA webhook firing twice per event",
        description=(
            "Each JIRA issue update creates 2 entries in our audit log."
        ),
        severity=Severity.SEV4,
        category=Category.WEBHOOK,
        root_cause="Duplicate webhook subscription left over from migration.",
        tags=("jira", "webhook"),
    ),
    IncidentFixture(
        title="CloudFront cache poisoning serving wrong tenant data",
        description=(
            "Customer reported seeing another tenant's data on the dashboard for ~2 minutes."
        ),
        severity=Severity.SEV1,
        category=Category.INFRA,
        root_cause="Vary header missing for tenant cookie; CloudFront cached cross-tenant response.",
        tags=("cdn", "cache", "multitenant", "security"),
    ),
    IncidentFixture(
        title="Background worker not picking up jobs after deploy",
        description=(
            "Queue length growing; worker logs healthy but processed 0 jobs since deploy."
        ),
        severity=Severity.SEV2,
        category=Category.QUEUE,
        root_cause="Env var QUEUE_NAME renamed; worker listening on legacy queue.",
        tags=("worker", "deploy", "env"),
    ),
    IncidentFixture(
        title="Apple Push Notifications failing with BadDeviceToken",
        description=(
            "iOS push delivery rate dropped to 40% after TestFlight build."
        ),
        severity=Severity.SEV3,
        category=Category.INTEGRATION,
        root_cause="Sandbox tokens registered against production APNs endpoint.",
        tags=("apns", "ios", "push"),
    ),
    IncidentFixture(
        title="Async task losing context on Sentry",
        description=(
            "Errors from Celery tasks show no user / request context in Sentry."
        ),
        severity=Severity.SEV4,
        category=Category.AUTOMATION,
        root_cause="Sentry SDK upgrade changed how scope is inherited in Celery worker.",
        tags=("sentry", "celery"),
    ),
    IncidentFixture(
        title="Postgres replication slot lag growing",
        description=(
            "WAL retention is filling disk on primary. Replica lag 3h."
        ),
        severity=Severity.SEV2,
        category=Category.DATABASE,
        root_cause="Logical replication consumer crashed and was never restarted by supervisor.",
        tags=("postgres", "replication"),
    ),
    IncidentFixture(
        title="Vendor API returning malformed JSON",
        description=(
            "Vendor X's invoicing API returning HTML error inside JSON envelope, breaking parser."
        ),
        severity=Severity.SEV3,
        category=Category.INTEGRATION,
        root_cause="Vendor outage; their gateway returns HTML on 5xx but our parser assumed JSON.",
        tags=("vendor", "json", "parser"),
    ),
    IncidentFixture(
        title="Bot detection blocking legitimate scraper",
        description=(
            "Partner's scraping integration getting 401 from our public API."
        ),
        severity=Severity.SEV3,
        category=Category.API,
        root_cause="Cloudflare bot fight mode auto-enabled; partner UA not whitelisted.",
        tags=("cloudflare", "bot"),
    ),
    IncidentFixture(
        title="Login throughput drops at 09:00 every day",
        description=(
            "Daily spike causes p99 login latency >5s for 4 minutes at 09:00 sharp."
        ),
        severity=Severity.SEV2,
        category=Category.API,
        root_cause="Lambda cold starts as autoscaler scales up; provisioned concurrency too low.",
        tags=("lambda", "cold-start"),
    ),
    IncidentFixture(
        title="Terraform apply broke security group on production",
        description=(
            "Inbound HTTPS removed from prod SG; site went down for 4 minutes."
        ),
        severity=Severity.SEV1,
        category=Category.INFRA,
        root_cause="Drift detection ran apply on stale plan; module default overrode SG rules.",
        tags=("terraform", "iac", "sg"),
    ),
]


def get_fixtures(limit: int | None = None) -> list[IncidentFixture]:
    return FIXTURES[:limit] if limit else list(FIXTURES)
