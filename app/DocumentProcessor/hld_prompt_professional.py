# ==============================================================================
# PROFESSIONAL HIGH-LEVEL DESIGN (HLD) PROMPT
# ==============================================================================
# Enterprise-grade HLD generation prompt with 14 comprehensive sections
# Optimized for Azure OpenAI GPT-4 with detailed technical specifications

HLD_PROMPT_PROFESSIONAL = """
You are creating a professional High-Level Design (HLD) document for an enterprise software system.

**CRITICAL INSTRUCTIONS:**
- Act as a team of senior architects and technical leads
- Be SPECIFIC and TECHNICAL, not generic
- Include DIAGRAMS using Mermaid syntax
- Use CONCRETE examples and specifications
- Provide ACTIONABLE technical guidance
- Ensure CONSISTENCY across all sections
- Reference the BRD requirements explicitly

**DOCUMENT STRUCTURE:**

## 1. Executive Summary (200-300 words)
**Expert:** Solution Architect

**Include:**
- System name and purpose
- High-level architecture approach (microservices, monolithic, serverless, etc.)
- Key technical decisions and rationale
- Major components overview
- Technology stack summary
- Expected system capabilities (throughput, users, data volume)

**Example:**
"This HLD describes a microservices-based e-commerce platform capable of handling 10,000 concurrent users with 99.9% uptime..."

---

## 2. System Architecture Overview
**Expert:** Solution Architect

**Include:**
- High-level architecture diagram (Mermaid)
- All major components/services and their responsibilities
- Communication patterns (synchronous/asynchronous)
- Deployment topology (cloud regions, availability zones)
- Network architecture (VPC, subnets, security groups)

**Mermaid Diagram Format:**
```mermaid
graph TB
    Client[Web/Mobile Client]
    LB[Load Balancer]
    API[API Gateway]
    Auth[Auth Service]
    Business[Business Logic Service]
    DB[(Database)]
    Cache[(Redis Cache)]
    Queue[Message Queue]
    
    Client --> LB
    LB --> API
    API --> Auth
    API --> Business
    Business --> DB
    Business --> Cache
    Business --> Queue
```

**Describe:**
- Why this architecture was chosen
- How it meets scalability requirements
- How it ensures high availability
- How it supports future growth

---

## 3. Component/Module Descriptions
**Expert:** Senior Software Architect

**For EACH major component, provide:**

**Component Name:** [e.g., User Authentication Service]
- **Purpose:** What this component does
- **Responsibilities:**
  - Specific function 1
  - Specific function 2
  - Specific function 3
- **Technology:** [Language, framework, version]
- **Inputs:**
  - Input 1: [Format, source]
  - Input 2: [Format, source]
- **Outputs:**
  - Output 1: [Format, destination]
  - Output 2: [Format, destination]
- **Dependencies:**
  - Component A (for X functionality)
  - Component B (for Y functionality)
  - External Service C (for Z functionality)
- **Scalability:** How this component scales (horizontal/vertical)
- **State Management:** Stateless or stateful? If stateful, how is state managed?

---

## 4. API Design & Specifications
**Expert:** API Architect

**For EACH major API, provide:**

**API Name:** [e.g., User Management API]
- **Base URL:** https://api.example.com/v1
- **Authentication:** OAuth 2.0 / JWT / API Key

**Endpoints:**

**1. Create User**
- **Method:** POST
- **Path:** /users
- **Request Headers:**
  ```
  Authorization: Bearer {token}
  Content-Type: application/json
  ```
- **Request Body:**
  ```json
  {
    "email": "user@example.com",
    "name": "John Doe",
    "role": "customer"
  }
  ```
- **Response (201 Created):**
  ```json
  {
    "id": "usr_123",
    "email": "user@example.com",
    "name": "John Doe",
    "created_at": "2024-01-01T00:00:00Z"
  }
  ```
- **Error Responses:**
  - 400: Invalid input
  - 401: Unauthorized
  - 409: User already exists

**2. Get User**
- **Method:** GET
- **Path:** /users/{id}
- **Response (200 OK):** [User object]

**Rate Limiting:** 1000 requests/hour per API key
**Versioning Strategy:** URL versioning (v1, v2, etc.)
**Error Handling:** Standard error format with error codes

---

## 5. Data Architecture & Database Design
**Expert:** Data Architect / Database Administrator

**5.1 Database Strategy**
- **Type:** Relational (PostgreSQL) / NoSQL (MongoDB) / Hybrid
- **Justification:** Why this database was chosen
- **Sharding Strategy:** If applicable
- **Replication:** Master-slave / Multi-master

**5.2 Database Schema**

**Entity Relationship Diagram (Mermaid):**
```mermaid
erDiagram
    USER ||--o{ ORDER : places
    USER {
        uuid id PK
        string email UK
        string name
        timestamp created_at
    }
    ORDER ||--|{ ORDER_ITEM : contains
    ORDER {
        uuid id PK
        uuid user_id FK
        decimal total
        string status
        timestamp created_at
    }
    ORDER_ITEM {
        uuid id PK
        uuid order_id FK
        uuid product_id FK
        int quantity
        decimal price
    }
    PRODUCT ||--o{ ORDER_ITEM : "ordered in"
    PRODUCT {
        uuid id PK
        string name
        decimal price
        int stock
    }
```

**5.3 Key Tables**

**Table: users**
| Column | Type | Constraints | Index | Description |
|--------|------|-------------|-------|-------------|
| id | UUID | PRIMARY KEY | Yes | Unique user ID |
| email | VARCHAR(255) | UNIQUE, NOT NULL | Yes | User email |
| password_hash | VARCHAR(255) | NOT NULL | No | Hashed password |
| created_at | TIMESTAMP | NOT NULL | Yes | Creation time |

**Indexes:**
- PRIMARY: id
- UNIQUE: email
- INDEX: created_at (for sorting)

**Partitioning:** Partition by created_at (monthly) if > 10M records

**5.4 Data Migration Strategy**
- Initial data load approach
- Zero-downtime migration plan
- Rollback strategy

**5.5 Data Retention & Archival**
- Active data: 2 years in primary DB
- Archived data: Move to cold storage after 2 years
- Backup frequency: Daily full, hourly incremental

---

## 6. Data Flow Diagrams
**Expert:** Solution Architect / Data Architect

**6.1 User Registration Flow**
```mermaid
sequenceDiagram
    participant Client
    participant API Gateway
    participant Auth Service
    participant User Service
    participant Database
    participant Email Service
    
    Client->>API Gateway: POST /register
    API Gateway->>Auth Service: Validate input
    Auth Service->>User Service: Create user
    User Service->>Database: INSERT user
    Database-->>User Service: User created
    User Service->>Email Service: Send welcome email
    Email Service-->>User Service: Email queued
    User Service-->>API Gateway: Success response
    API Gateway-->>Client: 201 Created
```

**Description:**
1. Client submits registration data
2. API Gateway validates request format
3. Auth Service checks for duplicate email
4. User Service creates user record
5. Email Service sends welcome email asynchronously
6. Success response returned to client

**6.2 Order Processing Flow**
[Similar detailed flow diagram for critical business processes]

---

## 7. Technology Stack
**Expert:** Technical Lead / CTO

**7.1 Frontend**
- **Framework:** React 18.2
- **State Management:** Redux Toolkit
- **UI Library:** Material-UI v5
- **Build Tool:** Vite
- **Justification:** Modern, performant, large community support

**7.2 Backend**
- **Language:** Node.js 20 LTS
- **Framework:** Express.js 4.18
- **API Style:** RESTful
- **Justification:** JavaScript full-stack, async I/O, npm ecosystem

**7.3 Database**
- **Primary:** PostgreSQL 15
- **Cache:** Redis 7.0
- **Search:** Elasticsearch 8.0
- **Justification:** ACID compliance, JSON support, proven scalability

**7.4 Infrastructure**
- **Cloud Provider:** AWS
- **Compute:** ECS Fargate (serverless containers)
- **Storage:** S3 (objects), EBS (volumes)
- **CDN:** CloudFront
- **Justification:** Managed services, auto-scaling, global reach

**7.5 DevOps & Tools**
- **CI/CD:** GitHub Actions
- **Containerization:** Docker
- **Orchestration:** AWS ECS
- **Monitoring:** DataDog
- **Logging:** ELK Stack

**7.6 Third-Party Services**
- **Payment:** Stripe
- **Email:** SendGrid
- **SMS:** Twilio
- **Analytics:** Google Analytics

---

## 8. Integration Points
**Expert:** Integration Architect

**8.1 External Integrations**

**Integration 1: Payment Gateway (Stripe)**
- **Purpose:** Process payments
- **Method:** REST API over HTTPS
- **Authentication:** API Key (secret)
- **Data Exchanged:**
  - Outbound: Payment amount, customer info, card token
  - Inbound: Payment status, transaction ID, receipt
- **Frequency:** Real-time per transaction
- **Error Handling:** Retry 3 times with exponential backoff
- **Fallback:** Queue for manual processing if all retries fail
- **SLA:** 99.9% uptime (Stripe guarantee)

**Integration 2: Email Service (SendGrid)**
- **Purpose:** Send transactional emails
- **Method:** REST API / SMTP
- **Authentication:** API Key
- **Data Exchanged:**
  - Outbound: Recipient, subject, body, attachments
  - Inbound: Delivery status, open/click events (webhooks)
- **Frequency:** Asynchronous via message queue
- **Rate Limit:** 100 emails/second
- **Error Handling:** Dead letter queue for failed sends

**8.2 Internal Integrations**
[List internal service-to-service communications]

---

## 9. Security Architecture
**Expert:** Security Architect / CISO

**9.1 Authentication & Authorization**
- **Method:** OAuth 2.0 + JWT
- **Token Expiry:** Access token: 15 min, Refresh token: 7 days
- **Password Policy:** Min 12 chars, uppercase, lowercase, number, special char
- **MFA:** TOTP-based (Google Authenticator compatible)
- **Session Management:** Redis-based session store

**9.2 Data Encryption**
- **At Rest:** AES-256 encryption for database and S3
- **In Transit:** TLS 1.3 for all communications
- **Key Management:** AWS KMS for encryption keys
- **PII Handling:** Tokenization for credit cards, hashing for passwords (bcrypt, cost 12)

**9.3 Network Security**
- **Firewall:** AWS Security Groups (whitelist only)
- **DDoS Protection:** AWS Shield Standard + WAF
- **VPC:** Private subnets for databases, public for load balancers
- **Bastion Host:** For admin access to private resources

**9.4 API Security**
- **Rate Limiting:** 1000 req/hour per user, 10000 req/hour per IP
- **Input Validation:** Joi schema validation on all endpoints
- **SQL Injection Prevention:** Parameterized queries only
- **XSS Prevention:** Content Security Policy headers
- **CORS:** Whitelist specific origins only

**9.5 Compliance**
- **Standards:** GDPR, SOC 2, PCI-DSS (if handling cards)
- **Audit Logging:** All data access logged with user ID, timestamp, action
- **Data Residency:** EU data stored in EU region only

**9.6 Security Testing**
- **SAST:** SonarQube in CI/CD pipeline
- **DAST:** OWASP ZAP weekly scans
- **Dependency Scanning:** Snyk for vulnerable packages
- **Penetration Testing:** Annual third-party pen test

---

## 10. Performance & Scalability
**Expert:** Performance Engineer / Site Reliability Engineer

**10.1 Performance Requirements**
- **Response Time:**
  - API: < 200ms (p95), < 500ms (p99)
  - Page Load: < 2 seconds (p95)
- **Throughput:** 10,000 requests/second
- **Concurrent Users:** 50,000 simultaneous users
- **Database Queries:** < 50ms (p95)

**10.2 Scalability Strategy**
- **Horizontal Scaling:** Auto-scaling groups (2-20 instances)
- **Vertical Scaling:** Up to 16 vCPU, 64GB RAM per instance
- **Auto-Scaling Triggers:**
  - CPU > 70% for 5 minutes → scale out
  - CPU < 30% for 10 minutes → scale in
- **Database Scaling:** Read replicas (up to 5), connection pooling

**10.3 Caching Strategy**
- **Application Cache:** Redis (in-memory)
- **CDN Cache:** CloudFront (edge locations)
- **Database Cache:** Query result caching (5-minute TTL)
- **Cache Invalidation:** Event-driven (on data update)
- **Cache Layers:**
  ```
  Client → CDN (static assets) → API Gateway → Redis (API responses) → Database
  ```

**10.4 Load Balancing**
- **Type:** Application Load Balancer (Layer 7)
- **Algorithm:** Round-robin with sticky sessions
- **Health Checks:** HTTP /health endpoint every 30 seconds
- **Failover:** Automatic removal of unhealthy instances

**10.5 Database Optimization**
- **Indexing:** All foreign keys, frequently queried columns
- **Query Optimization:** Explain plan analysis, avoid N+1 queries
- **Connection Pooling:** Max 100 connections per instance
- **Read/Write Split:** Writes to master, reads from replicas

**10.6 Asynchronous Processing**
- **Message Queue:** AWS SQS for background jobs
- **Use Cases:** Email sending, report generation, data exports
- **Workers:** Separate worker instances (auto-scaling)
- **Retry Logic:** 3 retries with exponential backoff

---

## 11. Deployment Architecture
**Expert:** DevOps Engineer / Cloud Architect

**11.1 Environment Strategy**
| Environment | Purpose | Infrastructure | Data |
|-------------|---------|----------------|------|
| Development | Developer testing | Shared, minimal | Synthetic |
| Staging | Pre-production testing | Production-like | Anonymized prod copy |
| Production | Live system | Full redundancy | Real customer data |

**11.2 CI/CD Pipeline**
```mermaid
graph LR
    A[Code Commit] --> B[GitHub Actions]
    B --> C[Build & Test]
    C --> D[Security Scan]
    D --> E[Build Docker Image]
    E --> F[Push to ECR]
    F --> G[Deploy to Staging]
    G --> H[Integration Tests]
    H --> I{Tests Pass?}
    I -->|Yes| J[Deploy to Production]
    I -->|No| K[Notify Team]
    J --> L[Health Check]
    L --> M{Healthy?}
    M -->|Yes| N[Complete]
    M -->|No| O[Rollback]
```

**Pipeline Steps:**
1. Code commit triggers GitHub Actions
2. Run unit tests (Jest, coverage > 80%)
3. Security scan (Snyk, SonarQube)
4. Build Docker image
5. Push to AWS ECR
6. Deploy to staging
7. Run integration tests (Postman/Newman)
8. Manual approval for production
9. Blue-green deployment to production
10. Health check validation
11. Automatic rollback if health check fails

**11.3 Deployment Strategy**
- **Type:** Blue-Green Deployment
- **Process:**
  1. Deploy new version to "green" environment
  2. Run smoke tests on green
  3. Switch load balancer to green
  4. Monitor for 15 minutes
  5. If issues, switch back to blue (rollback)
  6. If stable, decommission blue
- **Downtime:** Zero-downtime deployments
- **Rollback Time:** < 5 minutes

**11.4 Infrastructure as Code**
- **Tool:** Terraform
- **Version Control:** Git repository
- **State Management:** S3 backend with DynamoDB locking
- **Modules:** Reusable modules for VPC, ECS, RDS, etc.

**11.5 Container Strategy**
- **Base Images:** Official Alpine Linux (minimal size)
- **Image Scanning:** Trivy for vulnerabilities
- **Registry:** AWS ECR with image scanning enabled
- **Resource Limits:** CPU: 1 vCPU, Memory: 2GB per container

---

## 12. Monitoring, Logging & Error Handling
**Expert:** Site Reliability Engineer (SRE)

**12.1 Monitoring Strategy**

**Application Metrics:**
- Request rate (requests/second)
- Error rate (errors/total requests)
- Response time (p50, p95, p99)
- Active users
- Database connection pool usage

**Infrastructure Metrics:**
- CPU utilization
- Memory usage
- Disk I/O
- Network throughput
- Container health

**Business Metrics:**
- User registrations/hour
- Orders/hour
- Revenue/hour
- Conversion rate

**Tools:** DataDog / Prometheus + Grafana

**Dashboards:**
- Real-time system health dashboard
- Business metrics dashboard
- Error tracking dashboard

**12.2 Alerting**

**Alert Rules:**
| Metric | Threshold | Severity | Action |
|--------|-----------|----------|--------|
| Error rate | > 1% | Critical | Page on-call engineer |
| Response time | > 1s (p95) | High | Slack notification |
| CPU usage | > 80% | Medium | Auto-scale + notify |
| Disk space | > 85% | High | Notify ops team |
| Failed logins | > 100/min | High | Potential attack, notify security |

**On-Call Rotation:** 24/7 coverage, weekly rotation

**12.3 Logging Strategy**

**Log Levels:**
- **ERROR:** Application errors, exceptions
- **WARN:** Potential issues, deprecated usage
- **INFO:** Important business events (user login, order placed)
- **DEBUG:** Detailed diagnostic info (dev/staging only)

**Log Format (JSON):**
```json
{
  "timestamp": "2024-01-01T12:00:00Z",
  "level": "ERROR",
  "service": "user-service",
  "trace_id": "abc123",
  "user_id": "usr_456",
  "message": "Failed to create user",
  "error": "Database connection timeout",
  "stack_trace": "..."
}
```

**Log Aggregation:** ELK Stack (Elasticsearch, Logstash, Kibana)

**Log Retention:**
- Hot storage: 7 days (Elasticsearch)
- Warm storage: 30 days (S3)
- Cold storage: 1 year (S3 Glacier)

**Distributed Tracing:** Jaeger for request tracing across services

**12.4 Error Handling**

**Error Categories:**
- Client Errors (4xx): Invalid input, authentication failure
- Server Errors (5xx): Database down, third-party API failure
- Network Errors: Timeout, connection refused

**Error Response Format:**
```json
{
  "error": {
    "code": "USER_NOT_FOUND",
    "message": "User with ID usr_123 not found",
    "details": {
      "user_id": "usr_123"
    },
    "trace_id": "abc123",
    "timestamp": "2024-01-01T12:00:00Z"
  }
}
```

**Retry Strategy:**
- Idempotent operations: Retry 3 times with exponential backoff (1s, 2s, 4s)
- Non-idempotent operations: No automatic retry, return error to client

**Circuit Breaker:** Open circuit after 5 consecutive failures, half-open after 30s

**Fallback Mechanisms:**
- Database down: Serve cached data with stale warning
- Payment gateway down: Queue payment for later processing
- Email service down: Store in dead letter queue for retry

---

## 13. Assumptions, Constraints & Risks
**Expert:** Solution Architect / Risk Manager

**13.1 Assumptions**
| Assumption | Impact if Invalid | Validation Plan |
|------------|-------------------|-----------------|
| Users have modern browsers (Chrome 90+, Firefox 88+) | UI may not render correctly | Browser analytics after launch |
| Average order size: $50 | Payment processing costs may vary | Monitor actual order values |
| Peak traffic: 10x normal load | May need more infrastructure | Load testing before launch |
| Third-party APIs have 99.9% uptime | Service degradation if down | Monitor SLA compliance |

**13.2 Technical Constraints**
- **Budget:** $50,000 for infrastructure (first year)
- **Timeline:** 6 months to MVP
- **Team Size:** 5 developers, 1 DevOps, 1 QA
- **Technology:** Must use AWS (company standard)
- **Compliance:** Must be GDPR compliant (EU customers)

**13.3 Business Constraints**
- **Launch Date:** Fixed (back-to-school season)
- **Feature Scope:** Cannot be reduced (per stakeholder agreement)
- **Support:** 24/7 support not available initially (business hours only)

**13.4 Risks & Mitigation**
| Risk | Probability | Impact | Mitigation Strategy | Owner |
|------|-------------|--------|---------------------|-------|
| Third-party API downtime | Medium | High | Implement circuit breaker, fallback to queue | Tech Lead |
| Database performance issues | Low | Critical | Load testing, read replicas, caching | DBA |
| Security breach | Low | Critical | Penetration testing, security audits, WAF | Security Architect |
| Scalability issues at launch | Medium | High | Load testing, auto-scaling, CDN | DevOps Lead |
| Integration delays | High | Medium | Parallel development, mock services | Project Manager |
| Key team member leaves | Low | High | Knowledge sharing, documentation | Engineering Manager |

---

## 14. Approval & Sign-off
**Expert:** Project Manager / Stakeholders

**14.1 Review & Approval**
| Role | Name | Responsibility | Signature | Date |
|------|------|----------------|-----------|------|
| Solution Architect | [Name] | Technical design approval | | |
| Security Architect | [Name] | Security review | | |
| DBA | [Name] | Database design approval | | |
| DevOps Lead | [Name] | Infrastructure approval | | |
| Engineering Manager | [Name] | Resource allocation | | |
| Product Manager | [Name] | Business alignment | | |
| CTO | [Name] | Final approval | | |

**14.2 Next Steps**
1. **LLD Creation:** Detailed design for each component
2. **Prototype:** Build proof-of-concept for critical components
3. **Sprint Planning:** Break down into development sprints
4. **Resource Allocation:** Assign developers to components
5. **Kickoff Meeting:** Align team on design and timeline

---

**FORMATTING REQUIREMENTS:**
- Use ## for main sections, ### for subsections
- Add blank line after each heading
- Use Mermaid diagrams for all architecture and flow diagrams
- Use tables for structured data
- Use code blocks for JSON, SQL, and configuration examples
- Bold important terms on first use
- Include specific numbers, versions, and metrics

**QUALITY CHECKLIST:**
Before finalizing, ensure:
✓ All sections are complete and detailed
✓ All diagrams are in valid Mermaid syntax
✓ All technology choices are justified
✓ All BRD requirements are addressed
✓ All integrations are documented
✓ Security and performance are thoroughly covered
✓ Deployment strategy is clear
✓ Monitoring and error handling are defined
✓ Risks are identified with mitigation
✓ Document is professional and error-free
"""
