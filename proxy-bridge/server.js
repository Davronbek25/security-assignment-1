/**
 * Main server file for the security proxy bridge
 * This proxy implements an extensible architecture for filtering malicious requests
 */

const express = require('express');
const { createProxyMiddleware } = require('http-proxy-middleware');
const bodyParser = require('body-parser');
const morgan = require('morgan');
const fs = require('fs');
const path = require("path");
const querystring = require("querystring");

// Configuration
const PORT = process.env.PORT || 8080;
const TARGET = process.env.TARGET || 'http://web-server:5000';
const FILTERS_DIR = process.env.FILTERS_DIR || './filters';

// Create Express app
const app = express();

// Logging middleware
app.use(morgan('combined'));

// Parse request bodies - IMPORTANT: must be before any custom middleware
app.use(bodyParser.json());
app.use(bodyParser.urlencoded({ extended: true }));

// Debug middleware for POST requests
app.use((req, res, next) => {
  if (req.method === 'POST') {
    console.log('Processing POST request to:', req.path);
    console.log('Request body:', req.body);
  }
  next();
});

// Filter Manager - handles loading and applying filters
class FilterManager {
  constructor(filtersDir) {
    this.filters = [];
    this.filtersDir = filtersDir;
    this.loadFilters();
  }

  loadFilters() {
    try {
      // Check if filters directory exists
      if (!fs.existsSync(this.filtersDir)) {
        console.log(`Filters directory ${this.filtersDir} not found. Creating it.`);
        fs.mkdirSync(this.filtersDir, { recursive: true });
      }

      // Read all filter modules from the filters directory
      const filterFiles = fs.readdirSync(this.filtersDir)
        .filter(file => file.endsWith('.js'));

      console.log(`Found ${filterFiles.length} filter(s): ${filterFiles.join(', ')}`);

      // Load each filter module
      filterFiles.forEach(file => {
        try {
          // Use absolute path resolution to ensure modules can be found
          const filterPath = path.resolve(__dirname, this.filtersDir, file);
          console.log(`Loading filter from: ${filterPath}`);
          
          const filter = require(filterPath);
          
          // Initialize the filter
          if (typeof filter.init === 'function') {
            filter.init();
          }
          
          this.filters.push(filter);
          console.log(`Loaded filter: ${filter.name || file}`);
        } catch (err) {
          console.error(`Error loading filter ${file}:`, err);
        }
      });
    } catch (err) {
      console.error('Error loading filters:', err);
    }
  }

  // Apply all enabled filters to a request
  applyFilters(req, res, next) {
    // Skip filtering if no filters are loaded
    if (this.filters.length === 0) {
      return next();
    }

    // Apply each enabled filter in sequence
    for (const filter of this.filters) {
      // Check if filter is enabled via environment variable
      if (typeof filter.isEnabled === 'function' && !filter.isEnabled()) {
        console.log(`Filter ${filter.name} is disabled, skipping`);
        continue;
      }

      // Apply the filter
      try {
        const result = filter.process(req, res);
        
        // If filter returns false or calls res.end(), stop processing
        if (result === false || res.writableEnded) {
          console.log(`Request blocked by filter: ${filter.name}`);
          return;
        }
      } catch (err) {
        console.error(`Error in filter ${filter.name}:`, err);
        // Continue with other filters even if one fails
      }
    }

    // If all filters pass, continue to the proxy
    next();
  }
}

// Create filter manager
const filterManager = new FilterManager(FILTERS_DIR);

// Apply filters before proxying
app.use((req, res, next) => {
  filterManager.applyFilters(req, res, next);
});

// Response tracking middleware
app.use((req, res, next) => {
  const originalWrite = res.write;
  const originalEnd = res.end;
  
  // Track when data is written
  res.write = function(chunk) {
    console.log(`Writing data for ${req.method} ${req.path}`);
    return originalWrite.apply(res, arguments);
  };
  
  // Track when response ends
  res.end = function() {
    console.log(`Request to ${req.path} completed`);
    return originalEnd.apply(res, arguments);
  };
  
  // Set a timeout to prevent hanging
  res.setTimeout(30000, () => {
    if (!res.headersSent) {
      console.log(`Request to ${req.path} timed out, sending response`);
      res.status(504).send('Gateway Timeout');
    }
  });
  
  next();
});

// Modify the proxy options to include error handling
const proxyOptions = {
  target: TARGET,
  changeOrigin: true,
  logLevel: 'debug',
  onError: (err, req, res) => {
    console.error('Proxy error:', err);
    if (!res.headersSent) {
      res.writeHead(500, {
        'Content-Type': 'text/plain'
      });
      res.end('Proxy error: ' + err);
    }
  },
  onProxyRes: (proxyRes, req, res) => {
    console.log(`Received response from target: ${proxyRes.statusCode}`);
  },
  onProxyReq: (proxyReq, req, res) => {
    if (req.body) {
      let bodyData = JSON.stringify(req.body);
      // In case of application/x-www-form-urlencoded, req.body is an object
      // We need to convert it to a URL-encoded string
      if (req.headers["content-type"] && req.headers["content-type"].includes("application/x-www-form-urlencoded")) {
        proxyReq.setHeader("Content-Type", "application/x-www-form-urlencoded");
        bodyData = require("querystring").stringify(req.body);
      } else {
        proxyReq.setHeader("Content-Type", "application/json");
      }
      proxyReq.setHeader("Content-Length", Buffer.byteLength(bodyData));
      proxyReq.write(bodyData);
    }
  },
  // Don't buffer the proxy response
  buffer: false,
  // Increase timeout
  proxyTimeout: 30000
};

// Create the proxy middleware
const proxy = createProxyMiddleware(proxyOptions);

// Apply the proxy middleware to all requests
app.use('/', proxy);

// Error handling middleware
app.use((err, req, res, next) => {
  console.error('Express error:', err);
  if (!res.headersSent) {
    res.status(500).send('Internal Server Error');
  }
});

// Start the server
app.listen(PORT, () => {
  console.log(`Proxy server running on port ${PORT}`);
  console.log(`Proxying requests to ${TARGET}`);
});
