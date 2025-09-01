# Docker Security Assignment

## Overview

This project implements a security system with three Docker containers that demonstrate how to protect a vulnerable web application using a proxy/bridge with security filters. The system consists of:

1. **Vulnerable Web Server**: A Flask-based web application with multiple security vulnerabilities
2. **Security Proxy/Bridge**: A Node.js proxy server with extensible security filters
3. **Attacker**: A container with scripts to demonstrate exploits and their mitigation

The proxy/bridge component is designed with an extensible architecture that allows for dynamic loading of security filters, which can be enabled or disabled via environment variables.

### Components

#### 1. Vulnerable Web Server
- Built with Python Flask and SQLite
- Contains three vulnerabilities:
  - SQL Injection: Vulnerable user search functionality
  - Cross-Site Scripting (XSS): Unsanitized comment system
  - Command Injection: Vulnerable ping tool

#### 2. Security Proxy/Bridge
- Built with Node.js and Express
- Implements an extensible plugin architecture for security filters
- Features dynamic configuration via environment variables
- Includes three security filters:
  - SQL Injection Filter
  - XSS Filter
  - Command Injection Filter

#### 3. Attacker
- Python-based attack scripts
- Demonstrates exploitation of each vulnerability
- Shows the difference between direct attacks and attacks through the proxy
- Provides clear success/failure feedback

### Communication Flow

```
[Attacker] <---> [Proxy/Bridge] <---> [Vulnerable Web Server]
```

## Extensibility

The proxy/bridge component is designed to be extensible through a plugin architecture:

1. **Dynamic Module Loading**: Filters are loaded dynamically from the `filters` directory
2. **Standardized Interface**: Each filter implements a common interface:
   - `init()`: Initialize the filter
   - `process(req, res)`: Process and potentially block HTTP requests
   - `isEnabled()`: Check if the filter is enabled via environment variables
3. **Independent Configuration**: Each filter can be enabled/disabled independently via environment variables
4. **Easy Development**: New filters can be added by simply creating a new JavaScript file in the filters directory

## Building and Running

### Prerequisites

- Docker and Docker Compose installed
- Git (optional, for cloning the repository)

### Build and Run Instructions

1. Clone or download this repository:
   ```bash
   git clone <repository-url>
   cd docker-security-assignment
   ```

2. Build and start the containers:
   ```bash
   docker-compose up --build
   ```

3. Access the applications:
   - Vulnerable Web Server (direct): http://localhost:5000
   - Web Server via Security Proxy: http://localhost:8080

4. Run attack demonstrations:
   ```bash
   # In a new terminal
   winpty docker exec -it attacker python attack_manager.py
   ```

### Configuration Options

The proxy/bridge container supports the following environment variables:

- `PORT`: The port the proxy listens on (default: 8080)
- `TARGET`: The target web server URL (default: http://web-server:5000)
- `ENABLE_SQL_INJECTION_FILTER`: Enable/disable SQL injection protection (default: true)
- `ENABLE_XSS_FILTER`: Enable/disable XSS protection (default: true)
- `ENABLE_COMMAND_INJECTION_FILTER`: Enable/disable command injection protection (default: true)

You can modify these in the `docker-compose.yml` file or set them when running the container.

## Testing

### Manual Testing

1. Access the vulnerable web application directly at http://localhost:5000
2. Try the following attacks:
   - SQL Injection: Enter `' OR '1'='1` in the username search field
   - XSS: Post a comment containing `<script>alert('XSS')</script>`
   - Command Injection: Enter `google.com; ls -la` in the ping tool

3. Access the web application through the proxy at http://localhost:8080
4. Try the same attacks - they should be blocked by the proxy

### Automated Testing

The attacker container provides automated tests for all vulnerabilities:

```bash
docker exec -it attacker python attack_manager.py
```

This will present a menu to run individual attacks or all attacks in sequence. The output will show:
- Direct attacks (should succeed)
- Attacks through the proxy (should be blocked)

## Implementing Custom Filters

To create a new security filter:

1. Create a new JavaScript file in the `proxy-bridge/filters` directory, e.g., `myCustomFilter.js`
2. Implement the filter interface:

```javascript
// Environment variable to enable/disable this filter
const FILTER_ENABLED = process.env.ENABLE_MY_CUSTOM_FILTER !== 'false';

module.exports = {
  name: 'MyCustomFilter',
  
  init: function() {
    console.log(`My custom filter initialized. Enabled: ${FILTER_ENABLED}`);
  },
  
  isEnabled: function() {
    return FILTER_ENABLED;
  },
  
  process: function(req, res) {
    // Your filter logic here
    // Return true to allow the request, false to block it
    // You can also call res.status(403).send(...) to send a custom response
    
    return true;
  }
};
```

3. Add the corresponding environment variable to `docker-compose.yml`:

```yaml
environment:
  - ENABLE_MY_CUSTOM_FILTER=true
```

4. Restart the proxy container:

```bash
docker-compose restart proxy-bridge
```

## Project Structure

```
docker-security-assignment/
├── web-server/                # Vulnerable web server
│   ├── Dockerfile
│   ├── app.py                 # Flask application with vulnerabilities
│   ├── requirements.txt
│   └── templates/             # HTML templates
│       ├── index.html
│       ├── comments.html
│       └── ping.html
│
├── proxy-bridge/              # Security proxy
│   ├── Dockerfile
│   ├── package.json
│   ├── server.js              # Main proxy server with extensible architecture
│   └── filters/               # Security filter modules
│       ├── sqlInjectionFilter.js
│       ├── xssFilter.js
│       └── commandInjectionFilter.js
│
├── attacker/                  # Attack demonstration
│   ├── Dockerfile
│   ├── attack_manager.py      # Main attack script
│   ├── sql_injection_attack.py
│   ├── xss_attack.py
│   └── command_injection_attack.py
│
├── docker-compose.yml         # Docker Compose configuration
└── README.md                  # This documentation
```

## Vulnerabilities

This project demonstrates protection against the following vulnerabilities:

1. **SQL Injection**
   - OWASP Category: A1:2017-Injection
   - Description: Unsanitized user input is directly concatenated into SQL queries
   - Location: `/users` endpoint in the web server
   - Protection: Pattern-based detection in the SQL injection filter

2. **Cross-Site Scripting (XSS)**
   - OWASP Category: A7:2017-XSS
   - Description: User input is rendered without sanitization
   - Location: `/comments` endpoint in the web server
   - Protection: Pattern-based detection of script tags and other XSS vectors

3. **Command Injection**
   - OWASP Category: A1:2017-Injection
   - Description: User input is directly used in shell commands
   - Location: `/ping` endpoint in the web server
   - Protection: Detection of command separators and dangerous commands

## License

This project is provided for educational purposes only.
