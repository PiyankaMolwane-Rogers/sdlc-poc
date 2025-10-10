const fs = require('fs');
const path = require('path');

// Load environment variables
require('dotenv').config();

const proxyTemplate = {
  "/api/*": {
    "target": process.env.NODE_BASE_URL || "http://localhost:5000",
    "secure": false,
    "changeOrigin": true,
    "logLevel": "debug"
  },
  "/static/*": {
    "target": process.env.NODE_BASE_URL || "http://localhost:5000",
    "secure": false,
    "changeOrigin": true,
    "logLevel": "debug"
  }
};

// Write proxy configuration
fs.writeFileSync(
  path.join(__dirname, 'proxy.conf.generated.json'),
  JSON.stringify(proxyTemplate, null, 2)
);

console.log('Generated proxy configuration with NODE_BASE_URL:', process.env.NODE_BASE_URL || "http://localhost:5000");