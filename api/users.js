import supabase from './db-client.js';
import { cors, ok, fail, rateLimit, authContext, deny, hasRole, readBody, v, audit } from './_lib.js';

const ROLES = ['admin', 'operator', 'viewer'];

export default async function handler(req, res) {
  cors(req, res);
  if (req.method === 'OPTIONS') return res.status(204).end();
  if (!rateLimit(req, res)) return;
  const ctx = await authContext(req);
  if (ctx.error) return deny(res, ctx, 'users.read', 'app_users');
  try {
    if (req.method === 'GET' && req.query.me === '1') {
      if (!ctx.role) return ok(res, { registered: false, email: ctx.email, role: null });
      return ok(res, { registered: true, email: ctx.email, role: ctx.role, user: ctx.userRow });
    }
    if (req.method === 'GET') {
      if (!ctx.role) return deny(res, ctx, 'users.read', 'app_users');
      if (!hasRole(ctx, 'admin')) return deny(res, ctx, 'users.read', 'app_users');
      const { data, error } = await supabase.from('app_users').select('*').order('id');
      if (error) throw error;
      return ok(res, data);
    }
    const body = readBody(req);
    if (req.method === 'POST' && body.action === 'register') {
      if (ctx.role) return ok(res, { registered: true, role: ctx.role });
      if (!ctx.authId || ctx.authId === 'api-key') return fail(res, 400, 'validation', 'JWT auth required for registration.');
      const { data, error } = await supabase.from('app_users').insert({ auth_id: ctx.authId, email: ctx.email || 'unknown', display_name: v.str(body.display_name || (ctx.email || 'user').split('@')[0], 120) || 'user', role: 'viewer', active: true }).select().single();
      if (error) throw error;
      await audit(ctx.email, 'users.register', 'app_users:' + data.id, true, {});
      return ok(res, { registered: true, role: 'viewer' }, 201);
    }
    if (req.method === 'PUT') {
      if (!hasRole(ctx, 'admin')) return deny(res, ctx, 'users.update', 'app_users');
      const id = v.int(body.id, 1, 1e9);
      if (id === undefined) return fail(res, 400, 'validation', 'id is required.');
      const patch = {};
      if (body.role !== undefined) {
        const r = v.enum(body.role, ROLES);
        if (!r) return fail(res, 400, 'validation', 'invalid role.');
        patch.role = r;
      }
      if (body.active !== undefined) patch.active = !!body.active;
      if (body.display_name !== undefined) { const s = v.str(body.display_name, 120); if (!s) return fail(res, 400, 'validation', 'invalid display_name.'); patch.display_name = s; }
      if (Object.keys(patch).length === 0) return fail(res, 400, 'validation', 'nothing to update.');
      const cur = await supabase.from('app_users').select('*').eq('id', id).maybeSingle();
      if (!cur.data) return fail(res, 404, 'not_found', 'User not found.');
      if (cur.data.role === 'admin' && (patch.role !== undefined && patch.role !== 'admin' || patch.active === false)) {
        const ac = await supabase.from('app_users').select('id', { count: 'exact', head: true }).eq('role', 'admin').eq('active', true);
        if ((ac.count ?? 0) <= 1) return fail(res, 409, 'conflict', 'Cannot demote or disable the last active admin.');
      }
      const { data, error } = await supabase.from('app_users').update(patch).eq('id', id).select().single();
      if (error) throw error;
      await audit(ctx.email, 'users.update', 'app_users:' + id, true, { fields: Object.keys(patch) });
      return ok(res, data);
    }
    return fail(res, 405, 'method_not_allowed', 'Method not allowed');
  } catch (err) { console.error('users error:', err); return fail(res, 500, 'users_failed', err.message); }
}
