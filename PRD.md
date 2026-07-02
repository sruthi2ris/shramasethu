# Shram Sethu – Worker Marketplace & Recruitment Platform

## 1. Overview & Vision

Shram Sethu is a full-stack workforce management platform connecting workers,
employers, and consultants. It provides end-to-end recruitment, verification,
attendance, payroll, and compliance tools — designed for India's formal and
informal labor markets, with government integration support.

**Tech Stack:** React/Vite (PWA) · FastAPI · MySQL · SQLAlchemy + Alembic · Docker Compose

**Languages:** English + Hindi (react-i18next)

---

## 2. User Roles

| Role | Description | Charged |
|------|-------------|---------|
| Worker | Self-service profile, job applications, skill showcase | Free |
| Employer | Search, hire, manage workforce | Yes (posting fees, subscriptions) |
| Consultant | Intermediary — maintains worker database, recommends to employers | Yes (commissions per placement) |
| Admin | Platform management, analytics, verification oversight | No |
| Government | Publish schemes, access statistics | Phase 4 |

---

## 3. Feature Breakdown

### 3.1 Worker Registration
- Worker can create a self-service profile
- Register using mobile number and OTP
- Complete personal profile
- Upload profile photograph
- Add Aadhaar/Government ID
- Add address and current location
- Select preferred work locations
- Add languages known
- Mention expected salary/wages
- Specify availability (Immediate / Notice Period)
- Indicate willingness to relocate or travel

### 3.2 Skills & Job Profile
- Add primary skill
- Add multiple secondary skills
- Select trade/category (Electrician, Mason, Welder, Driver, Carpenter, Helper, Security, Housekeeping, etc.)
- Mention years of experience
- Upload work portfolio/photos/videos
- Add certifications and licenses
- Mention tools/equipment owned by the worker
- Select industries worked in
- Choose preferred job type:

  * Full-time
  * Part-time
  * Contract
  * Daily wage
  * Seasonal

### 3.3 Worker Verification

#### Verification Levels
- 🟢 **Verified** – All identity, documents, and skill verification completed.
- 🔵 **Partially Verified** – Some documents or skills verified.
- 🔴 **Verification Denied** – Verification failed or documents rejected.
- ⚪ **Pending Verification** – Awaiting review.

#### Verification Activities
- Identity verification
- Aadhaar verification (manual admin approval now, DigiLocker API later)
- Document verification
- Address verification
- Skill assessment
- Experience verification
- Employer verification
- Police verification (optional)
- Medical fitness verification (optional)

### 3.4 Worker Rating System
- Overall worker rating (1–5 stars)
- Employer ratings
- Attendance score
- Punctuality score
- Skill quality score
- Behaviour rating
- Safety compliance score
- Number of completed jobs
- Number of repeat employers
- Recommendation percentage
- Badge system:

  * Top Performer
  * Highly Recommended
  * Reliable Worker
  * Fast Learner
  * Safety Champion

### 3.5 Job Application
- Worker can browse jobs
- Apply based on skills
- Apply with one click
- Track application status
- Withdraw application
- Receive interview notifications
- Receive offer letters
- Accept or reject offers

Application Status:

* Applied
* Under Review
* Shortlisted
* Interview Scheduled
* Selected
* Rejected
* Joined

### 3.6 Transportation Support
- Worker requests transportation
- Employer provides transportation
- Pickup location mapping
- Drop location mapping
- Bus/Van allocation
- Route planning
- Driver assignment
- Live vehicle tracking (deferred — real-time skipped for MVP)
- Attendance through transport
- Transport reimbursement
- Daily travel reports

### 3.7 Consultant Management
- Consultants register on the platform (separate flow, shares some Employer features)
- Maintain worker database
- Search workers by skill
- Recommend workers to employers
- Manage candidate pipeline
- Upload resumes
- Track placement status
- View consultant performance dashboard
- Commission calculation
- Consultant ratings

### 3.8 Employee Referral Program
- Existing employee refers a worker
- Referral link/code generation
- Referral tracking
- Referral approval workflow
- Referral reward after successful joining

  * ₹100 per successful referral
- Referral history
- Referral leaderboard
- Fraud detection
- Referral payout reports

### 3.9 Consultant Incentive Model
- Fixed commission per placement
- Percentage-based commission
- Bonus for bulk hiring
- Monthly incentive reports
- Payment settlement (manual — tracked in system, actual transfer outside)
- GST invoice generation
- Consultant earnings dashboard

### 3.10 Smart Worker Search

Search by:

* Skill
* Experience
* Certification
* Rating
* Verification status
* Location
* Expected salary
* Availability
* Gender (where legally applicable)
* Age range (where legally applicable)
* Language
* Industry
* Trade
* Transportation availability

Advanced Filters

* Ready to join
* Willing to relocate
* Verified only
* Highly rated workers
* Nearby workers
* Previously hired workers

### 3.11 Organizations That Can Use This Database

#### Private Sector
* Manufacturing companies
* Construction companies
* Logistics companies
* Warehouses
* Hospitals
* Hotels
* Restaurants
* Retail chains
* Security agencies
* Facility management companies
* Staffing agencies
* MSMEs
* Large enterprises

#### Government & Public Sector
* Central Government departments
* State Government departments
* Municipal Corporations
* Panchayats
* Smart City Missions
* Public Sector Undertakings (PSUs)
* Railways
* Road Transport departments
* Public Works Departments (PWD)
* Skill Development Missions
* Employment Exchanges
* Labour Departments
* Disaster Response teams
* Government contractors

### 3.12 Government Employment Integration
- Publish government-approved job opportunities
- Skill development program enrollment
- Apprenticeship opportunities
- Public employment notifications
- Labour welfare scheme integration
- Digital employment exchange
- Worker verification for government projects
- Government contractor hiring
- Public infrastructure workforce allocation
- Employment statistics dashboard

### 3.13 Employer Features
- Search verified workers
- Shortlist candidates
- Schedule interviews
- Hire directly
- Bulk hiring
- Save worker profiles
- Compare workers
- Contact workers
- Verify documents
- View worker ratings
- View work history
- Generate employment contracts

### 3.14 Notifications
- New job matching worker skills
- Verification approved/rejected
- Interview scheduled
- Job offer received
- Referral reward credited
- Consultant commission released
- Transportation assigned
- Government job notifications
- Document expiry reminders
- Skill certification expiry alerts

### 3.15 Analytics & Reports
- Total registered workers
- Verified vs pending workers
- Skill-wise worker availability
- District/state-wise workforce
- Employment trends
- Hiring success rate
- Consultant performance
- Referral success rate
- Government hiring statistics
- Transportation utilization
- Worker retention reports
- Top-rated workers
- Most in-demand skills
- Placement conversion rate
- Employer hiring analytics

---

## 4. Data Models

### Existing (already in DB)

| Model | Epic | Purpose |
|-------|------|---------|
| User | epic1 | Base user with auth |
| Worker | epic3 | Basic worker record |
| Contractor | epic1 | Contractor entity |
| Employer | epic1 | Employer entity |
| Attendance | epic4 | Daily attendance records |
| Payroll | epic5 | Salary/payroll records |
| Compliance | epic6 | Statutory compliance |
| Grievance | epic7 | Worker grievance records |
| Incident | epic8 | Incident reports |
| Transportation | epic9 | Transport routes/vehicles |
| Audit | epic10 | Audit trail |
| Analytics | epic11 | Analytics snapshots |
| FoodProvision | epic12 | Meal plans |
| HealthCheckup | epic13 | Health records |
| AdvanceLoan | epic14 | Advance/loan records |
| UnionCBA | epic15 | Union and CBA agreements |

### New (to be created)

| Model | Purpose | Links To |
|-------|---------|----------|
| WorkerProfile | Extended profile (Aadhaar, address, photos, languages, salary, availability) | users |
| Skill | Skill definitions (primary, secondary, trade) | — |
| WorkerSkill | Many-to-many: worker ↔ skill with experience years | workers, skills |
| Portfolio | Worker portfolio items (photos, videos, docs) | workers |
| Certification | Worker certifications and licenses | workers |
| Verification | Verification records (type, status, verified_at, verified_by) | workers |
| WorkerRating | Rating submissions from employers | workers, employers |
| Badge | Badge definitions and worker-badge assignments | workers |
| Job | Job listings posted by employers | employers |
| JobApplication | Worker applications to jobs | workers, jobs |
| Interview | Interview scheduling | applications |
| Offer | Job offers | applications |
| Consultant | Consultant profiles (separate registration, shares employer features) | users |
| ConsultantWorker | Consultant ↔ worker relationship | consultants, workers |
| Placement | Consultant placement records | consultants, applications |
| Incentive | Consultant incentive/commission records | consultants |
| Referral | Employee referral records | users, workers |
| OrgProfile | Organization profiles (private + government) | users |
| Notification | In-app notification records | users |
| Consent | Worker data visibility preferences | workers |
| PlatformBilling | Employer/Consultant billing and invoices | users |
| TransportRoute | Transport routes and vehicle allocation | workers, sites |
| SearchFilter | Saved search filters | users |

---

## 5. API Endpoints

### Existing Endpoints (already working)

| Prefix | Epic | Endpoints |
|--------|------|-----------|
| `/api/v1/auth` | epic2 | login, register, OTP, password reset |
| `/api/v1/workers` | epic3 | CRUD, search, blacklist, skill upgrade |
| `/api/v1/attendance` | epic4 | checkin, checkout, breaks, sites, overtime |
| `/api/v1/payroll` | epic5 | summary, processing |
| `/api/v1/compliance` | epic6 | compliance records |
| `/api/v1/grievances` | epic7 | grievance CRUD |
| `/api/v1/incidents` | epic8 | incident CRUD |
| `/api/v1/transportation` | epic9 | routes, vehicles |
| `/api/v1/audit` | epic10 | audit trail |
| `/api/v1/analytics` | epic11 | analytics queries |
| `/api/v1/meal-plans` | epic12 | meal CRUD |
| `/api/v1` | epic13 | health checkups |
| `/api/v1` | epic14 | advance/loan |
| `/api/v1` | epic15 | union/CBA |

### New Endpoints (to be created)

#### Worker Profile (extends epic3)
- `POST /api/v1/workers/profile` — create/update extended profile
- `GET /api/v1/workers/profile/:id` — get full profile
- `POST /api/v1/workers/:id/portfolio` — upload portfolio item
- `POST /api/v1/workers/:id/skills` — add skills
- `GET /api/v1/workers/:id/verifications` — get verification status
- `PATCH /api/v1/workers/:id/consent` — update visibility preferences

#### Jobs (new epic)
- `POST /api/v1/jobs` — employer creates job
- `GET /api/v1/jobs` — search/filter jobs
- `GET /api/v1/jobs/:id` — job detail
- `POST /api/v1/jobs/:id/apply` — worker applies
- `PATCH /api/v1/jobs/:id/applications/:appId` — update status
- `POST /api/v1/jobs/:id/interviews` — schedule interview
- `POST /api/v1/jobs/:id/offers` — send offer

#### Verification (new epic)
- `POST /api/v1/verifications` — submit document
- `GET /api/v1/verifications/:workerId` — get status
- `PATCH /api/v1/verifications/:id` — admin approve/reject

#### Ratings (new epic)
- `POST /api/v1/ratings` — employer rates worker
- `GET /api/v1/ratings/:workerId` — get worker ratings
- `GET /api/v1/ratings/leaderboard` — top-rated workers

#### Consultants (new epic)
- `POST /api/v1/consultants` — register
- `GET /api/v1/consultants/:id/dashboard` — performance dashboard
- `POST /api/v1/consultants/:id/recommend` — recommend worker to employer
- `GET /api/v1/consultants/:id/placements` — placement history
- `GET /api/v1/consultants/:id/incentives` — incentive reports

#### Referrals (new epic)
- `POST /api/v1/referrals` — create referral
- `GET /api/v1/referrals` — referral history
- `GET /api/v1/referrals/leaderboard` — leaderboard
- `POST /api/v1/referrals/:id/approve` — approve referral

#### Notifications (new epic)
- `GET /api/v1/notifications` — list notifications
- `PATCH /api/v1/notifications/:id/read` — mark read

#### Search (extends epic3)
- `POST /api/v1/workers/search` — advanced search with filters
- `GET /api/v1/workers/search/saved` — saved searches
- `POST /api/v1/workers/search/saved` — save a search

#### Billing (new epic)
- `POST /api/v1/billing/invoice` — generate invoice
- `GET /api/v1/billing/:userId` — billing history
- `PATCH /api/v1/billing/:id/pay` — record payment

---

## 6. Frontend Pages

### Existing Pages (already built)

| Route | Page | Epic |
|-------|------|------|
| `/login` | LoginPage | epic1-auth |
| `/register` | RegisterPage | epic1-auth |
| `/forgot-password` | ForgotPasswordPage | epic1-auth |
| `/onboarding/employer` | EmployerOnboardingPage | epic1-auth |
| `/onboarding/worker` | WorkerOnboardingPage | epic1-auth |
| `/dashboard` | DashboardPage | — |
| `/workers` | WorkerListPage | epic2-workers |
| `/workers/add` | AddWorkerPage | epic2-workers |
| `/workers/:id` | WorkerDetailPage | epic2-workers |
| `/attendance` | AttendanceListPage | epic3-attendance |
| `/attendance/mark` | MarkAttendancePage | epic3-attendance |
| `/attendance/:id` | AttendanceDetailPage | epic3-attendance |

### New Pages (to be created)

| Route | Page | Feature |
|-------|------|---------|
| `/workers/:id/edit` | EditProfilePage | 3.1, 3.2 |
| `/workers/:id/portfolio` | PortfolioPage | 3.2 |
| `/workers/:id/verify` | VerificationPage | 3.3 |
| `/jobs` | JobListPage | 3.5, 3.10 |
| `/jobs/:id` | JobDetailPage | 3.5 |
| `/jobs/post` | PostJobPage | 3.13 |
| `/applications` | ApplicationsPage | 3.5 |
| `/consultants` | ConsultantListPage | 3.7 |
| `/consultants/:id` | ConsultantDetailPage | 3.7, 3.9 |
| `/referrals` | ReferralsPage | 3.8 |
| `/referrals/leaderboard` | LeaderboardPage | 3.8 |
| `/notifications` | NotificationsPage | 3.14 |
| `/analytics` | AnalyticsDashboard | 3.15 |
| `/transport` | TransportPage | 3.6 |
| `/government` | GovernmentPortal | 3.12 (Phase 4) |
| `/billing` | BillingPage | Platform billing |

---

## 7. Implementation Phases

### Phase 1 — Core MVP (Weeks 1–3)
Features: 1 (Registration), 2 (Skills), 5 (Job Application), 10 (Search), 13 (Employer)

- Extended worker profile with all fields
- Skill/trade models and CRUD
- Job posting and application flow
- Advanced search with filters
- Employer hiring dashboard
- MySQL from day 1
- PWA setup (vite-plugin-pwa)
- English + Hindi (react-i18next)
- Granular worker consent
- File storage: local dev, S3/R2 config ready
- Pytest unit + integration tests
- Playwright E2E for core flow
- Docker Compose setup

### Phase 2 — Trust & Quality (Weeks 4–5)
Features: 3 (Verification), 4 (Rating)

- Multi-type verification workflow (manual admin approval)
- Rating and badge system
- Verification badges on profiles

### Phase 3 — Ecosystem (Weeks 6–8)
Features: 6 (Transport), 7 (Consultant), 8 (Referral), 9 (Incentive)

- Transport route management
- Consultant registration and placement
- Referral program with rewards
- Incentive calculation and payouts (manual tracking)
- Platform billing (Employer/Consultant invoicing)
- Notifications (in-app)

### Phase 4 — Scale (Weeks 9–10)
Features: 11 (Organizations), 12 (Gov Integration), 14 (Notifications enhanced), 15 (Analytics)

- Organization profiles (private + government)
- Government scheme/job publishing (CMS-style admin)
- SMS notifications (StartMessaging/Free2SMS)
- Analytics dashboards
- DigiLocker API for Aadhaar verification

---

## 8. Technical Decisions

| Decision | Choice |
|----------|--------|
| Database | MySQL from day 1 |
| Frontend PWA | vite-plugin-pwa |
| i18n | react-i18next (English + Hindi) |
| File Storage | Local (dev) / S3 or R2 (prod) — config switch |
| Notifications | In-app (MVP), Email (already works), SMS (StartMessaging, later), Push (FCM, later) |
| Real-time | Skip for MVP |
| Aadhaar Verification | Manual admin approval, DigiLocker later |
| Payments | Manual tracking in system, actual transfer outside |
| Platform Billing | Employer/Consultant charged, Workers free |
| Testing | Pytest (unit + integration) + Playwright (E2E) |
| Deployment | Docker Compose (MySQL + FastAPI + Vite) |
| Consent | Granular — worker controls data visibility |

---

## 9. Success Metrics

- Worker registration completion rate > 70%
- Average time to hire < 7 days
- Worker verification rate > 60% within 30 days
- Employer return rate > 50% (hire again within 90 days)
- Consultant placement conversion > 20%
- Referral program participation > 15% of employees
- Average worker rating > 3.5 stars
- Notification open rate > 40%

---

## 10. Open Questions (Resolved)

| # | Question | Decision |
|---|----------|----------|
| 1 | MVP Scope | Core MVP first (Registration, Skills, Jobs, Search, Employer) |
| 2 | Consultant Role | Separate registration, shares some Employer features |
| 3 | Aadhaar Verification | Manual admin approval now, DigiLocker later |
| 4 | Monetization | Platform charges Employers & Consultants, not Workers |
| 5 | Notifications | In-app now, email works, SMS later, push later |
| 6 | Multi-language | English + Hindi from day one |
| 7 | Mobile App | PWA |
| 8 | File Storage | Local dev, S3/R2 production |
| 9 | Real-time | Skip for MVP |
| 10 | Government APIs | Skip, Phase 4 |
| 11 | Data Privacy | Granular consent |
| 12 | Database | MySQL from day 1 |
| 13 | Testing | Pytest + Playwright |
| 14 | Deployment | Docker Compose |
| 15 | Phases | 4 phases — Core MVP → Trust → Ecosystem → Scale |
