/**
 * SQL Injection Filter Module
 * 
 * This filter detects and blocks SQL injection attempts in request parameters
 */

// Environment variable to enable/disable this filter
const FILTER_ENABLED = process.env.ENABLE_SQL_INJECTION_FILTER !== 'false';

// SQL injection patterns to detect
const SQL_INJECTION_PATTERNS = [
  /'.*OR.*['"].*['"].*=.*/i,       // 'OR ''='
  /'.*OR.*\d+.*/i,                 // 'OR 1=1
  /'.*(UNION|SELECT|INSERT|UPDATE|DELETE|DROP).*/i, // SQL commands
  /'.*(FROM|WHERE).*(users|information_schema).*/i, // Table references
  /--+/,                           // SQL comments
  /;.*/                            // Multiple statements
];

module.exports = {
  name: 'SQLInjectionFilter',
  
  /**
   * Initialize the filter
   */
  init: function() {
    console.log(`SQL Injection filter initialized. Enabled: ${FILTER_ENABLED}`);
  },
  
  /**
   * Check if the filter is enabled via environment variable
   */
  isEnabled: function() {
    return FILTER_ENABLED;
  },
  
  /**
   * Process the request and detect SQL injection attempts
   * @param {Object} req - Express request object
   * @param {Object} res - Express response object
   * @returns {boolean} - true if request is safe, false if blocked
   */
  process: function(req, res) {
    // Check query parameters
    if (req.query) {
      for (const [param, value] of Object.entries(req.query)) {
        if (this.detectSqlInjection(value)) {
          console.log(`SQL Injection detected in query parameter '${param}': ${value}`);
          res.status(403).send('Security Alert: Potential SQL injection detected');
          return false;
        }
      }
    }
    
    // Check body parameters if present
    if (req.body) {
      for (const [param, value] of Object.entries(req.body)) {
        if (typeof value === 'string' && this.detectSqlInjection(value)) {
          console.log(`SQL Injection detected in body parameter '${param}': ${value}`);
          res.status(403).send('Security Alert: Potential SQL injection detected');
          return false;
        }
      }
    }
    
    // Check URL path for SQL injection
    if (this.detectSqlInjection(req.path)) {
      console.log(`SQL Injection detected in URL path: ${req.path}`);
      res.status(403).send('Security Alert: Potential SQL injection detected');
      return false;
    }
    
    return true;
  },
  
  /**
   * Detect SQL injection patterns in a string
   * @param {string} str - String to check
   * @returns {boolean} - true if SQL injection is detected
   */
  detectSqlInjection: function(str) {
    if (!str || typeof str !== 'string') {
      return false;
    }
    
    for (const pattern of SQL_INJECTION_PATTERNS) {
      if (pattern.test(str)) {
        return true;
      }
    }
    
    return false;
  }
};
