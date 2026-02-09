const express = require('express');
const bcrypt = require('bcrypt');
const jwt = require('jsonwebtoken');

module.exports = (pool, JWT_SECRET) => {
  const router = express.Router();

  // Signup route
  router.post('/signup', async (req, res) => {
    try {
      const { email, password } = req.body;

      // Validate input
      if (!email || !password) {
        return res.status(400).json({
          error: 'Email and password are required'
        });
      }

      try {
        // Check if user already exists
        const existingUserQuery = 'SELECT id FROM users WHERE email = $1';
        const existingUserResult = await pool.query(existingUserQuery, [email]);

        if (existingUserResult.rows.length > 0) {
          return res.status(409).json({
            error: 'User with this email already exists'
          });
        }

        // Hash password
        const saltRounds = 10;
        const hashedPassword = await bcrypt.hash(password, saltRounds);

        // Insert new user
        const insertUserQuery = `
          INSERT INTO users (email, password_hash)
          VALUES ($1, $2)
          RETURNING id, email
        `;
        const newUserResult = await pool.query(insertUserQuery, [email, hashedPassword]);

        const user = newUserResult.rows[0];

        // Generate JWT
        const token = jwt.sign(
          { id: user.id, email: user.email },
          JWT_SECRET,
          { expiresIn: '24h' }
        );

        console.log('New user created:', user.email);

        res.status(201).json({
          message: 'User created successfully',
          token,
          user: { id: user.id, email: user.email }
        });
      } catch (dbError) {
        // Handle database connection errors
        if (dbError.code === 'ECONNREFUSED' || dbError.message.includes('ECONNREFUSED')) {
          return res.status(500).json({
            error: 'Database connection error. Please contact administrator.'
          });
        }

        // Handle specific database constraint violations
        if (dbError.code === '23505') { // Unique violation
          return res.status(409).json({
            error: 'User with this email already exists'
          });
        }

        throw dbError; // Re-throw other errors to be caught by outer catch
      }

    } catch (error) {
      console.error('Signup error:', error);

      // Return generic error for database connection issues
      if (error.message.includes('ECONNREFUSED') || error.message.includes('database')) {
        return res.status(500).json({
          error: 'Service temporarily unavailable. Database connection error.'
        });
      }

      res.status(500).json({
        error: 'Internal server error during signup'
      });
    }
  });

  // Signin route
  router.post('/signin', async (req, res) => {
    try {
      const { email, password } = req.body;

      // Validate input
      if (!email || !password) {
        return res.status(400).json({
          error: 'Email and password are required'
        });
      }

      try {
        // Find user by email
        const userQuery = 'SELECT id, email, password_hash FROM users WHERE email = $1';
        const userResult = await pool.query(userQuery, [email]);

        if (userResult.rows.length === 0) {
          // Wait a bit to prevent timing attacks
          await bcrypt.compare(password, '$2b$10$dummyhash');
          return res.status(401).json({
            error: 'Invalid email or password'
          });
        }

        const user = userResult.rows[0];

        // Compare passwords
        const passwordMatch = await bcrypt.compare(password, user.password_hash);

        if (!passwordMatch) {
          return res.status(401).json({
            error: 'Invalid email or password'
          });
        }

        // Generate JWT
        const token = jwt.sign(
          { id: user.id, email: user.email },
          JWT_SECRET,
          { expiresIn: '24h' }
        );

        console.log('User signed in:', user.email);

        res.json({
          message: 'Signin successful',
          token,
          user: { id: user.id, email: user.email }
        });
      } catch (dbError) {
        // Handle database connection errors
        if (dbError.code === 'ECONNREFUSED' || dbError.message.includes('ECONNREFUSED')) {
          return res.status(500).json({
            error: 'Database connection error. Please contact administrator.'
          });
        }

        throw dbError; // Re-throw other errors to be caught by outer catch
      }

    } catch (error) {
      console.error('Signin error:', error);

      // Return generic error for database connection issues
      if (error.message.includes('ECONNREFUSED') || error.message.includes('database')) {
        return res.status(500).json({
          error: 'Service temporarily unavailable. Database connection error.'
        });
      }

      res.status(500).json({
        error: 'Internal server error during signin'
      });
    }
  });

  // Register route - alias for signup
  router.post('/register', async (req, res) => {
    // Simply call the signup handler
    try {
      const { email, password } = req.body;

      // Validate input
      if (!email || !password) {
        return res.status(400).json({
          error: 'Email and password are required'
        });
      }

      try {
        // Check if user already exists
        const existingUserQuery = 'SELECT id FROM users WHERE email = $1';
        const existingUserResult = await pool.query(existingUserQuery, [email]);

        if (existingUserResult.rows.length > 0) {
          return res.status(409).json({
            error: 'User with this email already exists'
          });
        }

        // Hash password
        const saltRounds = 10;
        const hashedPassword = await bcrypt.hash(password, saltRounds);

        // Insert new user
        const insertUserQuery = `
          INSERT INTO users (email, password_hash)
          VALUES ($1, $2)
          RETURNING id, email
        `;
        const newUserResult = await pool.query(insertUserQuery, [email, hashedPassword]);

        const user = newUserResult.rows[0];

        // Generate JWT
        const token = jwt.sign(
          { id: user.id, email: user.email },
          JWT_SECRET,
          { expiresIn: '24h' }
        );

        console.log('New user created:', user.email);

        res.status(201).json({
          message: 'User created successfully',
          access_token: token, // Using access_token to match expected response format
          token_type: 'Bearer',
          user_id: user.id,
          email: user.email
        });
      } catch (dbError) {
        // Handle database connection errors
        if (dbError.code === 'ECONNREFUSED' || dbError.message.includes('ECONNREFUSED')) {
          return res.status(500).json({
            error: 'Database connection error. Please contact administrator.'
          });
        }

        // Handle specific database constraint violations
        if (dbError.code === '23505') { // Unique violation
          return res.status(409).json({
            error: 'User with this email already exists'
          });
        }

        throw dbError; // Re-throw other errors to be caught by outer catch
      }

    } catch (error) {
      console.error('Registration error:', error);

      // Return generic error for database connection issues
      if (error.message.includes('ECONNREFUSED') || error.message.includes('database')) {
        return res.status(500).json({
          error: 'Service temporarily unavailable. Database connection error.'
        });
      }

      res.status(500).json({
        error: 'Internal server error during registration'
      });
    }
  });

  // Login route - alias for signin to match Better Auth expectations
  router.post('/login', async (req, res) => {
    try {
      const { email, password } = req.body;

      // Validate input
      if (!email || !password) {
        return res.status(400).json({
          error: 'Email and password are required'
        });
      }

      try {
        // Find user by email
        const userQuery = 'SELECT id, email, password_hash FROM users WHERE email = $1';
        const userResult = await pool.query(userQuery, [email]);

        if (userResult.rows.length === 0) {
          // Wait a bit to prevent timing attacks
          await bcrypt.compare(password, '$2b$10$dummyhash');
          return res.status(401).json({
            error: 'Invalid email or password'
          });
        }

        const user = userResult.rows[0];

        // Compare passwords
        const passwordMatch = await bcrypt.compare(password, user.password_hash);

        if (!passwordMatch) {
          return res.status(401).json({
            error: 'Invalid email or password'
          });
        }

        // Generate JWT
        const token = jwt.sign(
          { id: user.id, email: user.email },
          JWT_SECRET,
          { expiresIn: '24h' }
        );

        console.log('User logged in:', user.email);

        res.json({
          message: 'Login successful',
          access_token: token, // Using access_token to match expected response format
          token_type: 'Bearer',
          user_id: user.id,
          email: user.email
        });
      } catch (dbError) {
        // Handle database connection errors
        if (dbError.code === 'ECONNREFUSED' || dbError.message.includes('ECONNREFUSED')) {
          return res.status(500).json({
            error: 'Database connection error. Please contact administrator.'
          });
        }

        throw dbError; // Re-throw other errors to be caught by outer catch
      }

    } catch (error) {
      console.error('Login error:', error);

      // Return generic error for database connection issues
      if (error.message.includes('ECONNREFUSED') || error.message.includes('database')) {
        return res.status(500).json({
          error: 'Service temporarily unavailable. Database connection error.'
        });
      }

      res.status(500).json({
        error: 'Internal server error during login'
      });
    }
  });

  return router;
};