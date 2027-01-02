import supabase from './db-client.js';
import { cors, ok, fail, rateLimit, readBody, v, ALLOWED_IDS } from './_lib.js';
import crypto from 'crypto';

export default async function handler(req, res) {
  cors(req, res);
  if (req.method === 'OPTIONS') return res.status(204).end();
  if (!rateLimit(req, res)) return;

  // Fail closed - require authentication
  const authHeader = req.headers.authorization;
  const apikey = req.headers['x-api-key'];

  let userId = null;
  let userEmail = null;
  let userRole = null;
  let userRow = null;

  // Service role (admin) - server-side only
  if (process.env.SUPABASE_SERVICE_ROLE_KEY && apikey === process.env.SUPABASE_SERVICE_ROLE_KEY) {
    userId = 'service-role';
    userEmail = 'service@b33ko.dev';
    userRole = 'admin';
  } else if (authHeader && authHeader.startsWith('Bearer ')) {
    // JWT auth - verify with Supabase
    const token = authHeader.slice(7);
    try {
      const { data: { user }, error } = await supabase.auth.getUser(token);
      if (error || !user) {
        return fail(res, 401, 'unauthenticated', 'Invalid or expired token');
      }
      userId = user.id;
      userEmail = user.email;

      // Get user role from app_users table
      const { data: appUser, error: appError } = await supabase
        .from('app_users')
        .select('role,active,email')
        .eq('auth_id', userId)
        .single();

      if (appError && appError.code !== 'PGRST116') {
        console.error('App user lookup error:', appError);
      }

      if (appUser && appUser.active === false) return fail(res, 403, 'forbidden', 'Account is inactive');
      userRole = appUser?.role || null;
      userRow = appUser;
    } catch (e) {
      console.error('JWT verification failed:', e);
      return fail(res, 401, 'unauthenticated', 'Token verification failed');
    }
  } else {
    // No auth - deny access (fail closed)
    return fail(res, 401, 'unauthenticated', 'Authentication required');
  }

  const body = readBody(req);

  // GET /me
  if (req.method === 'GET' && req.query.me === '1') {
    if (!userRow) return ok(res, { registered: false, email: userEmail, role: null, user: null });
    return ok(res, { registered: true, email: userEmail, role: userRole, user: userRow });
  }

  // POST /users - only admin
  if (req.method === 'POST') {
    const action = body.action || 'create';
    if (action === 'register') {
      // Registration for new users - requires JWT with email
      if (!userEmail) {
        return fail(res, 400, 'validation', 'Email required for registration');
      }
      // Check if already registered
      const { data: existing, error: existingErr } = await supabase
        .from('app_users')
        .select('id,role,active')
        .eq('auth_id', userId)
        .single();

      if (existing) {
        if (existing.active === false) return fail(res, 403, 'forbidden', 'Account is inactive');
        return ok(res, { registered: true, role: existing.role || 'viewer' });
      }

      // Create new user
      const displayName = v.str(body.display_name || userEmail.split('@')[0], 120) || 'user';
      const { data, error } = await supabase
        .from('app_users')
        .insert({
          auth_id: userId,
          email: userEmail,
          display_name: displayName,
          role: 'viewer',
          active: true
        })
        .select()
        .single();

      if (error) {
        console.error('User creation error:', error);
        return fail(res, 500, 'database_error', 'Failed to create user');
      }

      return ok(res, { registered: true, role: 'viewer', user: data }, 201);
    }
  }

  // Other methods require admin
  if (userRole !== 'admin') {
    return fail(res, 403, 'forbidden', 'Admin access required');
  }

  return fail(res, 404, 'not_found', 'Endpoint not implemented');
}