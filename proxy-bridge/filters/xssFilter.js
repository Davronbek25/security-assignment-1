/**
 * Cross-Site Scripting (XSS) Filter Module
 * 
 * This filter detects and blocks XSS attempts in request parameters
 */

// Environment variable to enable/disable this filter
const FILTER_ENABLED = process.env.ENABLE_XSS_FILTER !== 'false';

// XSS patterns to detect
const XSS_PATTERNS = [
  /<script.*?>.*?<\/script>/i,     // <script> tags
  /javascript:/i,                  // javascript: protocol
  /on\w+\s*=\s*["'].*?["']/i,      // event handlers (onclick, onload, etc.)
  /<img.*?onerror.*?>/i,           // img onerror
  /<iframe.*?>.*?<\/iframe>/i,     // iframe tags
  /<object.*?>.*?<\/object>/i,     // object tags
  /<embed.*?>.*?<\/embed>/i,       // embed tags
  /eval\s*\(/i,                    // eval()
  /document\.cookie/i,             // document.cookie
  /document\.location/i            // document.location
];

module.exports = {
  name: 'XSSFilter',
  
  /**
   * Initialize the filter
   */
  init: function() {
    console.log(`XSS filter initialized. Enabled: ${FILTER_ENABLED}`);
  },
  
  /**
   * Check if the filter is enabled via environment variable
   */
  isEnabled: function() {
    return FILTER_ENABLED;
  },
  
  /**
   * Process the request and detect XSS attempts
   * @param {Object} req - Express request object
   * @param {Object} res - Express response object
   * @returns {boolean} - true if request is safe, false if blocked
   */
  process: function(req, res) {
    // Check query parameters
    if (req.query) {
      for (const [param, value] of Object.entries(req.query)) {
        if (this.detectXSS(value)) {
          console.log(`XSS detected in query parameter '${param}': ${value}`);
          res.status(403).send('Security Alert: Potential XSS attack detected');
          return false;
        }
      }
    }
    
    // Check body parameters if present
    if (req.body) {
      for (const [param, value] of Object.entries(req.body)) {
        if (typeof value === 'string' && this.detectXSS(value)) {
          console.log(`XSS detected in body parameter '${param}': ${value}`);
          res.status(403).send('Security Alert: Potential XSS attack detected');
          return false;
        }
      }
    }
    
    return true;
  },
  
  /**
   * Detect XSS patterns in a string
   * @param {string} str - String to check
   * @returns {boolean} - true if XSS is detected
   */
  detectXSS: function(str) {
    if (!str || typeof str !== 'string') {
      return false;
    }
    
    for (const pattern of XSS_PATTERNS) {
      if (pattern.test(str)) {
        return true;
      }
    }
    
    return false;
  }
};
