# Docker Security Assignment - Architecture Design

## Overview
This project implements a security system with three Docker containers:
1. A vulnerable web server
2. A proxy/bridge with filtering capabilities
3. An attacker container to demonstrate exploits

## Technology Stack

### 1. Vulnerable Web Server
- **Base Image**: Python (Flask) or Node.js
- **Vulnerabilities**:
  - SQL Injection (primary vulnerability)
  - Cross-Site Scripting (XSS)
  - Command Injection
- **Database**: SQLite for simplicity
- **Content**: Simple web application with user input forms vulnerable to attacks

### 2. Proxy/Bridge
- **Base Image**: Node.js
- **Key Features**:
  - HTTP proxy functionality
  - Extensible plugin architecture
  - Dynamic configuration via environment variables
  - Modular filter implementation
- **Extensibility Mechanism**:
  - Plugin-based architecture
  - Dynamic module loading
  - Configuration through environment variables
  - Standardized filter interface

### 3. Attacker
- **Base Image**: Python
- **Features**:
  - Scripts to demonstrate each vulnerability
  - Success/failure detection
  - Reporting capabilities

## Communication Flow
```
[Attacker] <---> [Proxy/Bridge] <---> [Vulnerable Web Server]
```

## Extensibility Design
The proxy/bridge will implement an extensible architecture allowing for:
1. Dynamic loading of filter modules
2. Configuration of filters via environment variables
3. Easy development of new filter modules

### Filter Module Interface
Each filter module will implement a standard interface:
- `init()`: Initialize the filter
- `process(request)`: Process and potentially modify/block HTTP requests
- `isEnabled()`: Check if the filter is enabled via environment variables

## Docker Compose Configuration
The Docker Compose file will:
- Define all three services
- Configure networking between containers
- Set up environment variables for dynamic configuration
- Mount volumes for development if needed

## Dynamic Configuration
Environment variables will control:
- Enabling/disabling specific vulnerability filters
- Logging levels
- Filter behavior parameters
