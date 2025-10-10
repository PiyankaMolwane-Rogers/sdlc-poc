const express = require('express');
const path = require('path');
const app = express();

// Serve static files from dist/sdlc
app.use(express.static(path.join(__dirname, 'dist/sdlc')));

// Handle Angular routing - send all requests to index.html
app.use((req, res) => {
  res.sendFile(path.join(__dirname, 'dist/sdlc/index.html'));
});

const port = process.env.PORT || 8080;
app.listen(port, () => {
  console.log(`Server running on port ${port}`);
  console.log(`Access your app at: http://localhost:${port}`);
});