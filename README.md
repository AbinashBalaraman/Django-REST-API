# Django-REST-API — Production Backend Services

## Overview
This repository contains a robust, scalable RESTful API service architected utilizing the Django REST Framework (DRF) and PostgreSQL. It demonstrates production-grade backend engineering principles including secure authentication workflows, robust data modeling, and automated asynchronous task scheduling.

## Architecture & Technology Stack
*   **Backend Framework**: Python, Django, Django REST Framework
*   **Relational Database**: PostgreSQL
*   **Caching & Tasks**: Redis (Celery integration ready)
*   **Authentication**: JWT (JSON Web Tokens)

## Core Features
*   **Robust Data Modeling**: Complex ORM relationships guaranteeing strict data integrity and efficient querying schemas.
*   **Secure Pipelines**: Enterprise-standard JWT authentication controlling read/write access correctly across endpoints.
*   **Performant API Iteration**: Serialized, paginated REST JSON responses built for immediate frontend integration.
*   **Scalable Architecture**: Docker-ready infrastructure allowing immediate horizontal scaling instances.

## Setup and Installation

### Prerequisites
*   Python 3.10+
*   PostgreSQL 14+

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/AbinashBalaraman/Django-REST-API.git
   cd Django-REST-API
   ```
2. Establish and activate a Python virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure local PostgreSQL credentials in a `.env` file.
5. Execute database migrations and initialize the server:
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

## License
Provided for portfolio demonstration and educational purposes.