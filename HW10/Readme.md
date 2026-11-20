# StudyPulse
### Smart Campus Study Space Availability & Environment Intelligence System

**Course:** System Engineering  
**Project Type:** Individual Project  
**Project Category:** Web-based Information System  
**Development Status:** Planning

---

## 1. Introduction

StudyPulse is a web-based campus study space availability and environment intelligence system designed to help university students find suitable places to study.

In many universities, students often have difficulty finding available study spaces, especially during examination periods or peak hours. They may need to visit several locations before finding an appropriate place. Furthermore, information about noise levels, available power outlets, air conditioning, and seating availability is often not accessible in real time.

StudyPulse aims to address these problems through a community-driven information platform. Students can check study space conditions, submit real-time reports, and explore locations based on their personal preferences.

The system collects user-submitted information, evaluates report freshness and reliability, and provides useful insights into campus study environments.

Unlike traditional room reservation systems, StudyPulse focuses on real-time environmental awareness and collaborative information sharing.

## 2. Problem Statement

Students face several common problems when searching for study spaces:

1. **Uncertain Availability:** Students cannot easily determine whether a study space currently has available seats.
2. **Lack of Environmental Information:** Information about noise levels, power outlets, and air conditioning is not readily available.
3. **Wasted Time:** Students may spend considerable time walking between different locations to find suitable spaces.
4. **Outdated Information:** Existing information may become inaccurate as the occupancy of a study space changes.
5. **Lack of Usage Insights:** Students and campus administrators have limited access to historical study space usage patterns.

StudyPulse addresses these issues by providing a centralized platform for collecting, updating, and analyzing study space information.

## 3. Project Objectives

The main objectives of StudyPulse are:

- To provide a centralized platform for viewing campus study space conditions.
- To allow students to report real-time study space availability.
- To help users find suitable study locations based on environmental preferences.
- To improve information reliability through report freshness and validation mechanisms.
- To analyze historical study space usage patterns.
- To provide administrators with tools to manage study spaces and user reports.

## 4. Target Users

### 4.1 Students

Students are the primary users of the system.

They can:
- Browse available study spaces.
- Check estimated occupancy levels.
- View environmental conditions.
- Submit study space reports.
- Filter spaces according to their preferences.

### 4.2 Administrators

Administrators are responsible for maintaining system information.

They can:
- Add, update, and remove study spaces.
- Review user-submitted reports.
- Manage user accounts.
- Monitor system activity.
- View overall usage statistics.

## 5. System Features

### 5.1 Study Space Dashboard

The dashboard provides an overview of registered campus study spaces.

Information includes:
- Study space name and location.
- Estimated occupancy level.
- Current noise level.
- Power outlet availability.
- Air conditioning condition.
- Last reported update time.

### 5.2 Smart Space Finder

Users can search and filter study spaces according to their preferences.

Available filters include:
- Occupancy level.
- Noise level.
- Study space type.
- Power outlet availability.
- Air conditioning availability.

The system can also recommend suitable spaces based on user-selected preferences.

### 5.3 Community Reporting System

Students can submit reports about the current conditions of a study space.

Report information includes:
- Selected study space.
- Estimated occupancy level.
- Noise level.
- Power outlet availability.
- Air conditioning condition.
- Submission timestamp.

Reports are used to update the information displayed on the dashboard.

### 5.4 Report Freshness and Reliability Mechanism

One of the main features of StudyPulse is its report freshness mechanism.

Because study space conditions change frequently, older reports should not be treated as equally reliable as recent reports.

The system will:
- Record the timestamp of every report.
- Prioritize recent reports when calculating current conditions.
- Reduce the reliability of older reports.
- Display the last update time.
- Mark outdated information as potentially unreliable.

The system may also consider the number of independent reports when calculating information confidence.

### 5.5 Usage Analytics

The analytics module processes historical reports and presents useful information.

Planned analytics include:
- Popular study spaces.
- Peak study hours.
- Occupancy trends.
- Noise level distributions.
- Daily and weekly usage patterns.

Charts will be used to make the information easier to understand.

### 5.6 Administrator Management

The administrator module provides basic system management functions.

Administrators can:
- Manage study space information.
- Review submitted reports.
- Remove inappropriate or invalid reports.
- Manage user accounts.
- View system statistics.

## 6. System Architecture

StudyPulse follows a three-tier web application architecture with a separate business logic layer.

### 6.1 Presentation Layer

**Technologies:** HTML, CSS, JavaScript

Responsibilities:
- Display the user interface.
- Handle user interactions.
- Display study space information.
- Present analytics and charts.
- Communicate with backend APIs.

### 6.2 Application Layer

**Technologies:** Node.js, Express.js

Responsibilities:
- Handle HTTP requests.
- Authenticate users.
- Validate submitted reports.
- Process study space information.
- Calculate report freshness and reliability.
- Provide RESTful API endpoints.

### 6.3 Business Logic Layer

Responsibilities:
- Evaluate report timestamps.
- Calculate current study space conditions.
- Handle report expiration.
- Process user-submitted information.
- Generate usage statistics.

### 6.4 Data Layer

**Technology:** SQLite

Responsibilities:
- Store user accounts.
- Store study space information.
- Store submitted reports.
- Store administrative information.
- Retrieve historical records for analytics.

## 7. Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Frontend | HTML5 | Page structure |
| Styling | CSS3 | User interface design |
| Client-side Logic | JavaScript | Interactive functionality |
| Backend | Node.js | Server-side runtime |
| Framework | Express.js | API and routing |
| Database | SQLite | Data storage |
| Data Visualization | Chart.js | Statistical charts |
| Authentication | Session-based Authentication | User authentication |
| Version Control | Git & GitHub | Source code management |
| Deployment | Cloudflare / VPS | System deployment |

## 8. Database Design

The initial database design includes the following tables.

### 8.1 Users

Stores user account information.

| Field | Description |
|---|---|
| user_id | Unique user identifier |
| username | Username |
| email | User email |
| password_hash | Hashed password |
| role | Student or administrator |
| created_at | Account creation time |

### 8.2 StudySpaces

Stores registered study space information.

| Field | Description |
|---|---|
| space_id | Unique space identifier |
| name | Study space name |
| location | Campus location |
| space_type | Library, classroom, or study room |
| has_outlets | Power outlet availability |
| has_air_conditioning | Air conditioning availability |
| created_at | Record creation time |

### 8.3 Reports

Stores user-submitted study space reports.

| Field | Description |
|---|---|
| report_id | Unique report identifier |
| user_id | User who submitted the report |
| space_id | Related study space |
| occupancy_level | Estimated occupancy |
| noise_level | Reported noise level |
| outlet_status | Outlet availability |
| air_conditioning_status | Air conditioning condition |
| created_at | Report submission time |

The database structure may be expanded during implementation according to system requirements.

## 9. Functional Requirements

The system must provide the following functions:

| ID | Requirement |
|---|---|
| FR-01 | Users can register and log in. |
| FR-02 | Users can browse registered study spaces. |
| FR-03 | Users can view current reported conditions. |
| FR-04 | Users can search and filter study spaces. |
| FR-05 | Users can submit study space reports. |
| FR-06 | The system records report timestamps. |
| FR-07 | The system evaluates report freshness. |
| FR-08 | The system identifies outdated information. |
| FR-09 | Users can view study space analytics. |
| FR-10 | Administrators can manage study spaces. |
| FR-11 | Administrators can review and manage reports. |
| FR-12 | Administrators can manage user accounts. |

## 10. Non-Functional Requirements

### 10.1 Performance

- The system should respond to normal user requests within a reasonable time.
- Database queries should be optimized for common search operations.
- The dashboard should display information efficiently.

### 10.2 Security

- User passwords must be securely hashed.
- Authentication must be implemented for protected functions.
- Administrator functions must require appropriate permissions.
- User input must be validated to prevent malicious data submission.

### 10.3 Reliability

- The system should handle invalid user input appropriately.
- Database operations should maintain data consistency.
- Outdated reports should not be presented as verified real-time information.

### 10.4 Usability

- The interface should be simple and intuitive.
- The system should support desktop and mobile browsers.
- Important information should be easy to identify.

### 10.5 Maintainability

- The source code should be organized into independent modules.
- Backend routes and business logic should be separated.
- Database operations should be maintainable and documented.

## 11. System Workflow

The main workflow is as follows:

1. A student accesses the StudyPulse website.
2. The student browses available campus study spaces.
3. The system retrieves the latest reports from the database.
4. The backend processes report timestamps and evaluates information freshness.
5. The system displays the estimated current conditions.
6. The student selects a study space based on personal preferences.
7. The student can submit a new report after checking the actual environment.
8. The system validates and stores the submitted report.
9. The dashboard updates its displayed information.
10. Historical reports are processed for usage analytics.

## 12. Testing Plan

The system will be tested through several testing methods.

### 12.1 Unit Testing

Test individual functions, including:
- User authentication.
- Report validation.
- Freshness calculation.
- Occupancy classification.
- Search and filtering logic.

### 12.2 Integration Testing

Test interactions between:
- Frontend and backend APIs.
- Backend and database.
- Authentication and authorization.
- Report submission and dashboard updates.

### 12.3 Functional Testing

Verify that all major system features work according to their requirements.

### 12.4 Security Testing

Check:
- Invalid login attempts.
- Unauthorized administrator access.
- Invalid input submission.
- Session handling.

### 12.5 User Acceptance Testing

Evaluate whether students can successfully find suitable study spaces and submit reports using the system.

## 13. Development Timeline

The project will be developed individually through the following phases.

| Phase | Tasks | Expected Result |
|---|---|---|
| Phase 1 | Requirement Analysis | Defined system requirements |
| Phase 2 | System Design | Architecture and database design |
| Phase 3 | Backend Development | REST APIs and database operations |
| Phase 4 | Frontend Development | Dashboard and search interface |
| Phase 5 | Feature Integration | Reporting and analytics |
| Phase 6 | Testing and Deployment | Tested and deployed application |

## 14. Expected Outcomes

At the end of the project, StudyPulse is expected to provide:

1. A functional web-based campus study space information platform.
2. A user authentication and account management system.
3. A study space search and filtering system.
4. A community-based reporting mechanism.
5. A report freshness and reliability evaluation mechanism.
6. A data visualization and analytics dashboard.
7. An administrative management interface.

The completed system will demonstrate how software engineering principles can be applied to solve a practical campus problem through requirements analysis, system architecture, database design, implementation, integration, and testing.

## 15. Future Improvements

Possible future improvements include:

- Integration with campus IoT sensors for automatic occupancy detection.
- AI-based study space recommendations.
- QR code check-ins for improving report reliability.
- Interactive campus maps.
- Notification services for preferred study spaces.
- Advanced occupancy prediction using historical data.

These improvements may be considered after the core system has been successfully implemented.

## 16. Conclusion

StudyPulse aims to improve the campus study experience by providing accessible and continuously updated information about study spaces.

By combining community-based reporting, report freshness evaluation, data processing, and usage analytics, the system provides a practical solution to the problem of finding suitable study environments.

This project also provides an opportunity to apply the fundamental principles of System Engineering throughout the software development lifecycle, from requirement analysis and system design to implementation, testing, and deployment.

---

**Project Name:** StudyPulse  
**Project Type:** Individual Software Engineering Project  
**Course:** System Engineering