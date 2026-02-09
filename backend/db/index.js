const { Pool } = require('pg');

// Database connection to Neon DB
const pool = new Pool({
  connectionString: process.env.DATABASE_URL,
  ssl: {
    rejectUnauthorized: false // For Neon DB serverless
  }
});

// Test database connection
pool.query('SELECT NOW()', (err, res) => {
  if (err) {
    console.error('Database connection error:', err.stack);
  } else {
    console.log('Connected to Neon DB successfully');
  }
});

module.exports = {
  query: (text, params) => pool.query(text, params),
  pool
};