const fs = require('fs');
const { pool } = require('./index');

async function initDB() {
  try {
    const sql = fs.readFileSync(__dirname + '/init.sql', 'utf8');
    await pool.query(sql);
    console.log('Database initialized successfully');
    process.exit(0);
  } catch (error) {
    console.error('Error initializing database:', error);
    process.exit(1);
  }
}

initDB();