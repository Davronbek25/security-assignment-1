/**
 * Command Injection Filter Module
 * 
 * This filter detects and blocks command injection attempts in request parameters
 */

// Environment variable to enable/disable this filter
const FILTER_ENABLED = process.env.ENABLE_COMMAND_INJECTION_FILTER !== 'false';

// Command injection patterns to detect
const COMMAND_INJECTION_PATTERNS = [
  /;.*$/,                          // Command separator (;)
  /\|.*$/,                         // Pipe operator (|)
  /&&.*$/,                         // Logical AND operator (&&)
  /\|\|.*$/,                       // Logical OR operator (||)
  /`.*`/,                          // Backticks
  /\$\(.*\)/,                      // Command substitution $()
  />\s*\w+/,                       // Output redirection
  /<\s*\w+/,                       // Input redirection
  /\bnc\b/,                        // netcat
  /\bcurl\b/,                      // curl
  /\bwget\b/,                      // wget
  /\bbash\b/,                      // bash
  /\bsh\b/,                        // sh
  /\bpython\b/,                    // python
  /\bperl\b/,                      // perl
  /\bruby\b/                       // ruby
];

module.exports = {
  name: 'CommandInjectionFilter',
  
  /**
   * Initialize the filter
   */
  init: function() {
    console.log(`Command Injection filter initialized. Enabled: ${FILTER_ENABLED}`);
  },
  
  /**
   * Check if the filter is enabled via environment variable
   */
  isEnabled: function() {
    return FILTER_ENABLED;
  },
  
  /**
   * Process the request and detect command injection attempts
   * @param {Object} req - Express request object
   * @param {Object} res - Express response object
   * @returns {boolean} - true if request is safe, false if blocked
   */
  process: function(req, res) {
    // Check query parameters
    if (req.query) {
      for (const [param, value] of Object.entries(req.query)) {
        if (this.detectCommandInjection(value)) {
          console.log(`Command Injection detected in query parameter '${param}': ${value}`);
          res.status(403).send('Security Alert: Potential command injection detected');
          return false;
        }
      }
    }
    
    // Check body parameters if present
    if (req.body) {
      for (const [param, value] of Object.entries(req.body)) {
        if (typeof value === 'string' && this.detectCommandInjection(value)) {
          console.log(`Command Injection detected in body parameter '${param}': ${value}`);
          res.status(403).send('Security Alert: Potential command injection detected');
          return false;
        }
      }
    }
    
    return true;
  },
  
  /**
   * Detect command injection patterns in a string
   * @param {string} str - String to check
   * @returns {boolean} - true if command injection is detected
   */
  detectCommandInjection: function(str) {
    if (!str || typeof str !== 'string') {
      return false;
    }
    
    for (const pattern of COMMAND_INJECTION_PATTERNS) {
      if (pattern.test(str)) {
        return true;
      }
    }
    
    return false;
  }
};
