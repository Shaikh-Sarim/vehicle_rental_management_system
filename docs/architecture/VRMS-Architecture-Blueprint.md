# Vehicle Rental Management System

## Complete Architecture and Database Blueprint

**Status:** Planning deliverable only. Application coding requires explicit approval.

**Technology:** Python 3, FastAPI, Pydantic, SQLAlchemy, Alembic, PostgreSQL, Jinja2, HTML, CSS, Vanilla JavaScript

---

## 1. Project Overview

VRMS is a layered, role-based web application for managing vehicles, customers, employees, bookings, payments, returns, maintenance, and reports.

### Actors

- **Admin:** Full operational and administrative access.
- **Staff:** Booking, customer, vehicle availability, return, and maintenance operations.
- **Customer:** Registration, vehicle browsing, booking, cancellation, payment history, and invoices.

### Objective

Maintain a reliable rental lifecycle while enforcing permissions, pricing rules, vehicle availability, booking conflicts, and historical record integrity.

## 2. Requirements

### Functional Modules

- Authentication and role management
- Operational dashboard
- Vehicle and category management
- Customer and employee management
- Rental planning and booking
- Simulated payment processing
- Vehicle return and late-charge calculation
- Maintenance scheduling
- Revenue and operational reporting
- CSV and printable report exports

### Non-Functional Requirements

- PostgreSQL-compatible persistence
- Clear separation of responsibilities
- Secure password hashing
- Backend authorization
- Responsive, accessible interface
- Transactional booking operations
- Parameterized SQLAlchemy queries
- Automated service, API, repository, and pattern tests
- Environment-based configuration
- Structured logs with sensitive data excluded
- Database migrations managed by Alembic

## 3. Confirmed Business Rules

- A customer can view or cancel only their own bookings.
- A staff member cannot grant administrator privileges.
- Vehicles are soft-deactivated, not deleted.
- Categories are soft-deactivated.
- Users are deactivated rather than physically deleted.
- Pending, confirmed, and active bookings reserve the vehicle.
- Cancelled, rejected, and completed bookings do not reserve the vehicle.
- A pending booking is valid for 30 minutes; after that, it is cancelled.
- Later category or rental-plan price changes do not alter existing bookings.
- Real financial transactions are prohibited; payment processing is simulated.

### Pricing Rules

- **Daily plan:** whole calendar days, using the effective daily vehicle rate.
- **Weekly plan:** whole weeks plus remaining days. Remaining days use the effective daily rate.
- **Monthly plan:** whole calendar months plus remaining days. Remaining days use the effective daily rate.
- The booking stores total amount and rate snapshots after successful validation.
- Late charges use the effective daily rate multiplied by late calendar days.
- Checkout and return on the same calendar date is one rental day.

## 4. System Architecture

```mermaid
flowchart TB
  Browser[Browser - HTML, CSS, JavaScript]
  Jinja[Jinja2 Presentation]
  Routes[API and Page Routes]
  Dependencies[Authentication and Permissions]
  Services[Application Services]
  Patterns[Bridge, Adapter, Command, Chain]
  Repositories[Repositories]
  ORM[SQLAlchemy ORM]
  DB[(PostgreSQL)]

  Browser --> Jinja
  Jinja --> Routes
  Routes --> Dependencies
  Routes --> Services
  Services --> Patterns
  Services --> Repositories
  Repositories --> ORM
  ORM --> DB
```

### Layer Responsibilities

- **Presentation:** Responsive templates, forms, tables, charts, navigation, and browser validation.
- **Routing:** HTTP concerns, Pydantic validation, authorization dependencies, and response rendering.
- **Services:** Coordinate use cases and repositories and enforce application rules.
- **Patterns:** Implement reusable business mechanisms.
- **Repositories:** Execute database queries and isolate SQLAlchemy details from services.
- **Models:** Represent relational database entities.
- **Cross-cutting:** Security, permissions, logging, configuration, exceptions, and testing.

### Dependency Direction

Routes depend on services. Services depend on repository interfaces and pattern abstractions. Repositories depend on SQLAlchemy models. Models do not depend on services or routes.

## 5. Final Folder Structure

```text
vehicle-rental-management-system/
├── app/
│   ├── main.py
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   ├── permissions.py
│   │   ├── exceptions.py
│   │   └── logging.py
│   ├── database/
│   │   ├── connection.py
│   │   ├── base.py
│   │   └── session.py
│   ├── models/
│   ├── schemas/
│   ├── repositories/
│   ├── services/
│   ├── patterns/
│   │   ├── bridge/
│   │   ├── adapter/
│   │   ├── command/
│   │   └── chain/
│   ├── api/
│   │   ├── dependencies.py
│   │   └── routes/
│   ├── templates/
│   └── static/
│       ├── css/
│       ├── js/
│       ├── images/
│       └── icons/
├── migrations/
├── seed/
│   ├── seed.sql
│   └── README.md
├── tests/
├── docs/
│   ├── architecture/
│   ├── diagrams/
│   └── project_documentation/
├── .env.example
├── .gitignore
├── alembic.ini
├── requirements.txt
└── README.md
```

### Module Responsibilities

- `core/security.py`: password hashing, credential verification, and session tokens.
- `core/permissions.py`: role and ownership authorization.
- `database/session.py`: database sessions and transactions.
- `repositories/`: entity-specific database operations.
- `services/booking_service.py`: booking coordination, status transitions, and conflict checks.
- `services/return_service.py`: late charges and return state transitions.
- `patterns/`: implementations of all four required design patterns.
- `api/routes/`: thin HTTP request and response handlers.

## 6. Database Design

| Entity | Key Attributes | Important Constraints |
|---|---|---|
| users | id, full_name, email, password_hash, role, is_active | Unique email |
| customers | id, user_id, phone, address, driving_license_number, license_expiry | Unique user_id and license |
| employees | id, user_id, employee_code, department, phone, employment_status | Unique user_id and employee code |
| vehicle_categories | id, name, description, default_daily_rate, is_active | Unique name |
| vehicles | id, category_id, registration_number, brand, model, year, daily_rate, status | Unique registration |
| rental_plans | id, name, duration_type, duration_value, multiplier, is_active | Unique plan name/type |
| bookings | id, customer_id, vehicle_id, rental_plan_id, dates, status, amounts | Existing references, valid dates |
| payments | id, booking_id, amount, method, status, reference, payment_date | Unique transaction reference |
| maintenance | id, vehicle_id, description, dates, cost, status | Valid date ordering |
| booking_events | id, booking_id, event_type, old_status, new_status, actor_id | Optional audit trail |

### Recommended Types

- IDs: `BigInteger` or `UUID`.
- Email, phone, registration, and references: `String(...)`.
- Money: `Numeric(12, 2)`.
- Dates: `Date`.
- Timestamps: `TIMESTAMPTZ`.
- Status fields: PostgreSQL ENUM or constrained string/Enum values.
- Text descriptions: `Text`.
- Important records: soft deactivation rather than physical deletion.

```mermaid
erDiagram
  USERS ||--o| CUSTOMERS : owns
  USERS ||--o| EMPLOYEES : owns
  VEHICLE_CATEGORIES ||--o{ VEHICLES : classifies
  CUSTOMERS ||--o{ BOOKINGS : creates
  VEHICLES ||--o{ BOOKINGS : is_reserved_by
  RENTAL_PLANS ||--o{ BOOKINGS : defines
  BOOKINGS ||--o{ PAYMENTS : receives
  VEHICLES ||--o{ MAINTENANCE : requires
  USERS ||--o{ BOOKING_EVENTS : performs
  BOOKINGS ||--o{ BOOKING_EVENTS : has

  USERS {
    bigint id PK
    varchar email UK
    varchar password_hash
    varchar role
    boolean is_active
  }
  CUSTOMERS {
    bigint id PK
    bigint user_id UK_FK
    varchar phone
    varchar license_number UK
    date license_expiry
  }
  EMPLOYEES {
    bigint id PK
    bigint user_id UK_FK
    varchar employee_code UK
    varchar department
  }
  VEHICLE_CATEGORIES {
    bigint id PK
    varchar name UK
    numeric default_daily_rate
  }
  VEHICLES {
    bigint id PK
    bigint category_id FK
    varchar registration_number UK
    numeric daily_rate
    varchar status
  }
  RENTAL_PLANS {
    bigint id PK
    varchar name UK
    varchar duration_type
  }
  BOOKINGS {
    bigint id PK
    bigint customer_id FK
    bigint vehicle_id FK
    bigint rental_plan_id FK
    date start_date
    date expected_return_date
    date actual_return_date
    varchar status
    numeric total_amount
  }
  PAYMENTS {
    bigint id PK
    bigint booking_id FK
    numeric amount
    varchar method
    varchar status
    varchar reference UK
  }
  MAINTENANCE {
    bigint id PK
    bigint vehicle_id FK
    date maintenance_date
    date expected_completion_date
    varchar status
  }
  BOOKING_EVENTS {
    bigint id PK
    bigint booking_id FK
    bigint actor_id FK
    varchar event_type
  }
```

## 7. Booking Conflict Prevention

The PostgreSQL exclusion constraint will reserve intervals for pending, confirmed, and active bookings:

- Range: `[start_date, expected_return_date + 1 day)`
- Dimension: `vehicle_id`
- Constraint: `EXCLUDE USING gist (vehicle_id WITH =, reservation_range WITH &&)`
- PostgreSQL extension: `btree_gist`

The booking service will additionally:

1. Begin a transaction.
2. Acquire a PostgreSQL transaction-level advisory lock for the vehicle.
3. Check overlapping active bookings.
4. Check overlapping maintenance periods.
5. Insert or update the booking.
6. Commit atomically.

This prevents two nearly simultaneous booking requests from succeeding.

## 8. Design Patterns

### Bridge: Rental Pricing

```mermaid
classDiagram
  class RentalPlan {
    <<abstraction>>
    category: VehicleCategory
    calculateCharge(start, end)
  }
  class DailyRental
  class WeeklyRental
  class MonthlyRental
  class VehicleCategory {
    <<interface>>
    dailyRate
    calculatePlanCharge(plan, start, end)
  }
  class SedanCategory
  class SUVCategory
  class VanCategory

  RentalPlan o-- VehicleCategory
  RentalPlan <|-- DailyRental
  RentalPlan <|-- WeeklyRental
  RentalPlan <|-- MonthlyRental
  VehicleCategory <|.. SedanCategory
  VehicleCategory <|.. SUVCategory
  VehicleCategory <|.. VanCategory
```

The plan and category vary independently. A new duration plan or category can be added without expanding into a subclass matrix.

### Adapter: Payment Providers

```mermaid
classDiagram
  class PaymentProcessor {
    <<interface>>
    process(request): PaymentResult
  }
  class CardPaymentAdapter
  class WalletPaymentAdapter
  class BankTransferAdapter
  class CardProviderSDK
  class WalletProviderSDK
  class BankTransferProviderSDK
  class PaymentService

  PaymentProcessor <|.. CardPaymentAdapter
  PaymentProcessor <|.. WalletPaymentAdapter
  PaymentProcessor <|.. BankTransferAdapter
  CardPaymentAdapter --> CardProviderSDK
  WalletPaymentAdapter --> WalletProviderSDK
  BankTransferAdapter --> BankTransferProviderSDK
  PaymentService --> PaymentProcessor
```

Adapters translate a common payment request into provider-specific simulated calls and translate responses into an application `PaymentResult`.

### Command: Business Operations

```mermaid
classDiagram
  class Command {
    <<interface>>
    execute(): CommandResult
  }
  class CreateBookingCommand
  class CancelBookingCommand
  class ProcessVehicleReturnCommand
  class RegisterVehicleCommand
  class CommandInvoker
  class BookingService
  class ReturnService
  class VehicleService

  Command <|.. CreateBookingCommand
  Command <|.. CancelBookingCommand
  Command <|.. ProcessVehicleReturnCommand
  Command <|.. RegisterVehicleCommand
  CommandInvoker --> Command
  CreateBookingCommand --> BookingService
  CancelBookingCommand --> BookingService
  ProcessVehicleReturnCommand --> ReturnService
  RegisterVehicleCommand --> VehicleService
```

The invoker logs command name, actor, result, and timestamp. Generic undo is not claimed; cancellation and return use explicit domain state transitions.

### Chain of Responsibility: Booking Validation

```mermaid
classDiagram
  class BookingHandler {
    <<interface>>
    setNext(handler)
    handle(context): ValidationResult
  }
  class CustomerEligibilityHandler
  class RentalDateValidationHandler
  class VehicleAvailabilityHandler
  class MaintenanceConflictHandler
  class PaymentVerificationHandler
  class BookingValidationChain

  BookingHandler <|.. CustomerEligibilityHandler
  BookingHandler <|.. RentalDateValidationHandler
  BookingHandler <|.. VehicleAvailabilityHandler
  BookingHandler <|.. MaintenanceConflictHandler
  BookingHandler <|.. PaymentVerificationHandler
  BookingValidationChain --> BookingHandler
```

Validation order:

1. Active customer and valid license.
2. Valid pickup and return dates.
3. Vehicle available and category matches plan.
4. No maintenance conflict.
5. Valid payment details or simulated preauthorization.

A failed handler stops processing and returns a controlled error.

## 9. UI/UX Design

### Color Palette

- Graphite: `#202124`
- Ivory: `#F5F2EA`
- Champagne gold: `#C6A15B`
- Soft gold: `#D6B875`
- Deep bronze: `#9C793E`
- White: `#FFFFFF`

### Layout

- Graphite sidebar
- Ivory content area
- Compact top bar
- Clear page headers
- Ivory or white management surfaces
- Gold only for active navigation, primary actions, fine borders, and selected indicators
- Maximum border-radius: 8px
- Visible focus indicators
- WCAG AA text contrast

### Reusable Components

- Buttons and icon buttons
- Form fields
- Tables
- Pagination
- Status badges
- Modal dialogs
- Alerts
- Empty states
- Metric blocks
- Page headers
- Breadcrumbs
- Charts
- Printable report layout

## 10. Security Architecture

- Argon2 or bcrypt password hashing
- Secure, HTTP-only, SameSite session/JWT cookie
- Environment-loaded secret key and database configuration
- Generic invalid-login response
- Security headers middleware
- Service-level and route-level ownership checks
- Backend role checks independently of frontend display
- Passwords, tokens, and license details excluded from logs
- SQLAlchemy query parameterization
- Upload MIME type, extension, size, and storage validation
- Global friendly exception handlers
- CSRF protection for browser state-changing POST requests
- Secure cookies and debug-disabled production configuration

## 11. Testing Architecture

Use an isolated PostgreSQL test database. SQLite may supplement fast unit tests, but booking concurrency and exclusion constraints must be tested against PostgreSQL.

Tests must cover authentication, role restrictions, vehicle operations, duplicate registrations, customers, employees, booking validation, overlapping bookings, concurrent requests, maintenance conflicts, Bridge combinations, Adapter outcomes, Command execution, Chain rejection paths, payment states, returns, maintenance, dashboard values, and reports.

Testing tools:

- Pytest
- FastAPI TestClient
- Pytest fixtures
- Isolated database sessions
- Transaction rollback or per-test database recreation

## 12. Deployment Architecture

The default production runtime is a Python-compatible host such as Railway, Render, or Fly.io. This supports persistent FastAPI processes and PostgreSQL migrations better than many serverless setups.

Vercel may be considered only after verifying that the FastAPI entry point, PostgreSQL pooling, static assets, migrations, and secure cookies work in its runtime.

Required environment variables:

- `DATABASE_URL`
- `SECRET_KEY`
- `APP_ENV`
- `COOKIE_SECURE`
- `COOKIE_SAMESITE`
- `CORS_ORIGINS`
- `LOG_LEVEL`

Database credentials and secret keys must never be committed.

## 13. Seed Data

The `seed/seed.sql` script must create exactly:

- 5 users
- 5 customers
- 5 employees
- 5 vehicles
- 5 vehicle categories

It must create no initial bookings, payments, or maintenance records. Statements must be idempotent and keyed by stable natural or unique values.

## 14. Additional System Diagrams

### 14.1 Use Case Diagram

```mermaid
flowchart LR
  Customer([Customer])
  Staff([Staff])
  Admin([Admin])

  Customer --> Register([Register account])
  Customer --> Browse([Browse vehicles])
  Customer --> Book([Create booking])
  Customer --> Cancel([Cancel own booking])
  Customer --> Pay([Pay for booking])
  Customer --> History([View own history])
  Customer --> Invoice([View or print invoice])

  Staff --> ManageBooking([Manage bookings])
  Staff --> ManageCustomer([View and update customers])
  Staff --> ManageVehicle([Manage vehicle availability])
  Staff --> ProcessReturn([Process vehicle return])
  Staff --> Maintenance([Manage maintenance])

  Admin --> AllAdmin([Manage users and all operations])
  Admin --> Categories([Manage categories])
  Admin --> Reports([View and export reports])
```

### 14.2 Booking Sequence Diagram

```mermaid
sequenceDiagram
  actor Customer
  participant Route as Booking Route
  participant Auth as Permission Dependency
  participant Service as BookingService
  participant Chain as Booking Validation Chain
  participant Repo as BookingRepository
  participant DB as PostgreSQL
  participant Pattern as Bridge Pricing

  Customer->>Route: Submit booking request
  Route->>Auth: Authenticate and authorize
  Auth-->>Route: Customer identity
  Route->>Service: create_booking(context)
  Service->>Chain: Validate customer, dates, vehicle, maintenance, and payment
  Chain-->>Service: Validation successful
  Service->>Pattern: Calculate rental charge
  Pattern-->>Service: Total and rate snapshot
  Service->>DB: Begin transaction and acquire vehicle lock
  Service->>Repo: Insert booking atomically
  Repo->>DB: Check overlap and commit
  DB-->>Repo: Booking committed
  Repo-->>Service: Booking entity
  Service-->>Route: Confirmed or pending booking
  Route-->>Customer: Booking response
```

### 14.3 Payment Sequence Diagram

```mermaid
sequenceDiagram
  actor StaffOrCustomer as Staff or Customer
  participant Route as Payment Route
  participant Service as PaymentService
  participant Adapter as PaymentProcessor Adapter
  participant Repo as PaymentRepository
  participant DB as PostgreSQL

  StaffOrCustomer->>Route: Submit payment
  Route->>Service: process_payment(booking, method)
  Service->>Adapter: process(PaymentRequest)
  Adapter-->>Service: PaymentResult
  alt Payment succeeds
    Service->>Repo: Create successful payment record
    Repo->>DB: Insert payment transaction
    Service-->>Route: Successful result
  else Payment fails
    Service-->>Route: Controlled payment failure
  end
  Route-->>StaffOrCustomer: Payment response
```

### 14.4 Booking Activity Diagram

```mermaid
flowchart TD
  Start([Booking submitted]) --> Auth{Authenticated and authorized?}
  Auth -->|No| RejectAuth[Return authorization error]
  Auth -->|Yes| Chain[Run booking validation chain]
  Chain --> Eligible{Customer eligible?}
  Eligible -->|No| Reject[Stop and return validation error]
  Eligible -->|Yes| Dates{Dates valid?}
  Dates -->|No| Reject
  Dates -->|Yes| Vehicle{Vehicle available?}
  Vehicle -->|No| Reject
  Vehicle -->|Yes| Maintenance{Maintenance conflict?}
  Maintenance -->|Yes| Reject
  Maintenance -->|No| Payment{Payment valid?}
  Payment -->|No| Reject
  Payment -->|Yes| Lock[Begin transaction and lock vehicle]
  Lock --> Conflict{Overlapping booking exists?}
  Conflict -->|Yes| Rollback[Rollback transaction]
  Rollback --> Reject
  Conflict -->|No| Price[Calculate persisted price snapshot]
  Price --> Create[Create booking]
  Create --> Commit[Commit transaction]
  Commit --> Done([Booking confirmed or pending])
```

### 14.5 Component Diagram

```mermaid
flowchart TB
  subgraph Presentation[Presentation Layer]
    Templates[Jinja2 Templates]
    Static[CSS and JavaScript]
  end

  subgraph Routing[Routing and Controller Layer]
    PageRoutes[Page Routes]
    APIRoutes[API Routes]
    Dependencies[Authentication and Permissions]
  end

  subgraph Application[Application and Business Layer]
    Services[Application Services]
    Patterns[Bridge, Adapter, Command, Chain]
  end

  subgraph Data[Data Access Layer]
    Repositories[Repositories]
    Models[SQLAlchemy Models]
  end

  Templates --> PageRoutes
  Static --> PageRoutes
  PageRoutes --> Dependencies
  APIRoutes --> Dependencies
  Dependencies --> Services
  Services --> Patterns
  Services --> Repositories
  Repositories --> Models
  Models --> PostgreSQL[(PostgreSQL)]
```

### 14.6 Deployment Diagram

```mermaid
flowchart LR
  Browser[Customer or Administrator Browser]

  subgraph Host[Python-compatible Web Host]
    Uvicorn[Uvicorn ASGI Server]
    FastAPI[FastAPI Application]
    Static[Static Assets]
  end

  subgraph Database[Managed Database Service]
    Postgres[(PostgreSQL)]
  end

  subgraph Storage[Object or Local Storage]
    Images[Vehicle Images]
  end

  Browser -->|HTTPS| Uvicorn
  Uvicorn --> FastAPI
  FastAPI --> Static
  FastAPI -->|SQLAlchemy| Postgres
  FastAPI -->|Read and write| Images
```

### 14.7 Booking State Machine

```mermaid
stateDiagram-v2
  [*] --> Pending: Customer submits valid booking
  Pending --> Confirmed: Payment or staff confirmation succeeds
  Pending --> Cancelled: Timeout or customer cancels
  Confirmed --> Active: Pickup is recorded
  Confirmed --> Cancelled: Eligible cancellation occurs
  Active --> Completed: Vehicle is returned
  Pending --> Rejected: Validation or payment fails
  Confirmed --> Rejected: Administratively rejected
  Completed --> [*]
  Cancelled --> [*]
  Rejected --> [*]
```

### 14.8 Vehicle State Machine

```mermaid
stateDiagram-v2
  [*] --> Available: Vehicle registered and approved
  Available --> Reserved: Pending or confirmed booking
  Reserved --> Rented: Booking becomes active
  Reserved --> Available: Booking cancelled or rejected
  Rented --> Available: Vehicle returned with no maintenance need
  Rented --> UnderMaintenance: Return with repair requirement
  Available --> UnderMaintenance: Maintenance scheduled
  UnderMaintenance --> Available: Maintenance completed
  Available --> Inactive: Administrator deactivates vehicle
  UnderMaintenance --> Inactive: Administrator deactivates vehicle
  Inactive --> [*]
```

### 14.9 Package Diagram

```mermaid
flowchart TB
  app[app]
  core[app.core]
  database[app.database]
  models[app.models]
  schemas[app.schemas]
  repositories[app.repositories]
  patterns[app.patterns]
  services[app.services]
  api[app.api]
  templates[app.templates]
  static[app.static]

  app --> core
  app --> database
  app --> api
  api --> schemas
  api --> services
  api --> templates
  api --> static
  services --> patterns
  services --> repositories
  services --> schemas
  repositories --> models
  repositories --> database
  models --> database
```

### 14.10 SOLID Principle Mapping

| Principle | Implementation in VRMS |
|---|---|
| Single Responsibility | Routes handle HTTP, services coordinate workflows, repositories query data, and patterns implement isolated mechanisms. |
| Open/Closed | New rental plans, payment adapters, command types, and validation handlers can be added without rewriting the coordinating service. |
| Liskov Substitution | Every concrete category, payment adapter, command, and chain handler implements the expected abstraction contract. |
| Interface Segregation | Payment, repository, command, and handler interfaces expose only operations required by their clients. |
| Dependency Inversion | Services depend on repository interfaces and pattern abstractions; FastAPI dependencies assemble concrete implementations. |

## 15. Implementation Roadmap

1. Project configuration and dependencies
2. Database engine and sessions
3. SQLAlchemy models
4. Pydantic schemas
5. Alembic migration
6. Repositories
7. Security and permission infrastructure
8. Bridge pattern
9. Adapter pattern
10. Command pattern
11. Chain of Responsibility
12. Authentication
13. Vehicle, category, customer, and employee modules
14. Booking module
15. Payment module
16. Return module
17. Maintenance module
18. Report module
19. Shared templates, CSS, JavaScript, and navigation
20. Dashboard and management pages
21. Seed script and setup documentation
22. Tests
23. Deployment documentation
24. Final diagrams and academic report

## 16. Risks and Assumptions

### Assumptions

- PostgreSQL is available for production and conflict testing.
- No external payment or map integration is required.
- Vehicle images are stored locally or in a managed object store.
- A customer profile is required before creating a booking.
- Employee permissions are limited to Staff or Admin.
- Pending bookings reserve a vehicle for 30 minutes.

### Risks

- Exclusion constraints require `btree_gist`.
- Serverless connection limits may affect database pooling.
- File storage may be temporary on serverless platforms.
- Brute-force login attempts require rate limiting in production.
- Maintenance and booking overlap rules must remain consistent across transitions.
- Vehicle status and active booking status can drift unless operations are transactional.

The architecture and database blueprint are complete and approved for implementation.
