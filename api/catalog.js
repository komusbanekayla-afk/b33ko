import supabase from './db-client.js';
import { cors, ok, fail, rateLimit, authContext, deny, hasRole, readBody, v, audit, activity } from './_lib.js';

const STATUSES = ['In v1.0', 'Record only', 'Blueprint'];

export default async function handler(req, res) {
  cors(req, res);
  if (req.method === 'OPTIONS') return res.status(204).end();
  if (!rateLimit(req, res)) return;
  const ctx = await authContext(req);
  if (ctx.error || !ctx.role) return deny(res, ctx, 'catalog.read', 'catalog_items');
  try {
    if (req.method === 'GET') {
      const { q, category, status, limit } = req.query;
      let query = supabase.from('catalog_items').select('*').order('category').order('name').limit(Math.min(Number(limit) || 500, 1000));
      if (q) query = query.ilike('name', '%' + String(q).slice(0, 200).replace(/[%_]/g, '') + '%');
      if (category) query = query.eq('category', String(category).slice(0, 120));
      if (status && STATUSES.includes(status)) query = query.eq('status', status);
      const { data, error } = await query;
      if (error) throw error;
      return ok(res, data);
    }
    if (!hasRole(ctx, 'admin', 'operator')) return deny(res, ctx, 'catalog.write', 'catalog_items');
    const body = readBody(req);
    if (req.method === 'POST') {
      const name = v.str(body.name, 200);
      const category = v.str(body.category, 120);
      if (!name || !category) return fail(res, 400, 'validation', 'name and category are required.');
      const status = v.enum(body.status || 'Blueprint', STATUSES) || 'Blueprint';
      if (status === 'In v1.0' && !hasRole(ctx, 'admin')) return deny(res, ctx, 'catalog.promote', 'catalog_items');
      const { data, error } = await supabase.from('catalog_items').insert({ name, category, about: v.optStr(body.about, 500), status, tool: v.optStr(body.tool, 120), enabled: body.enabled !== false }).select().single();
      if (error) throw error;
      await audit(ctx.email, 'catalog.create', 'catalog_items:' + data.id, true, { name, status });
      return ok(res, data, 201);
    }
    if (req.method === 'PUT') {
      const id = v.int(body.id, 1, 1e9);
      if (id === undefined) return fail(res, 400, 'validation', 'id is required.');
      const patch = {};
      if (body.name !== undefined) { const s = v.str(body.name, 200); if (!s) return fail(res, 400, 'validation', 'invalid name.'); patch.name = s; }
      if (body.category !== undefined) { const s = v.str(body.category, 120); if (!s) return fail(res, 400, 'validation', 'invalid category.'); patch.category = s; }
      if (body.about !== undefined) patch.about = v.optStr(body.about, 500);
      if (body.tool !== undefined) patch.tool = v.optStr(body.tool, 120);
      if (body.enabled !== undefined) patch.enabled = !!body.enabled;
      if (body.status !== undefined) {
        const s = v.enum(body.status, STATUSES);
        if (!s) return fail(res, 400, 'validation', 'invalid status.');
        if (s === 'In v1.0' && !hasRole(ctx, 'admin')) return deny(res, ctx, 'catalog.promote', 'catalog_items');
        patch.status = s;
      }
      const { data, error } = await supabase.from('catalog_items').update(patch).eq('id', id).select().single();
      if (error) throw error;
      await audit(ctx.email, 'catalog.update', 'catalog_items:' + id, true, {});
      return ok(res, data);
    }
    if (req.method === 'DELETE') {
      if (!hasRole(ctx, 'admin')) return deny(res, ctx, 'catalog.delete', 'catalog_items');
      const id = v.int(body.id, 1, 1e9);
      if (id === undefined) return fail(res, 400, 'validation', 'id is required.');
      const { error } = await supabase.from('catalog_items').delete().eq('id', id);
      if (error) throw error;
      await audit(ctx.email, 'catalog.delete', 'catalog_items:' + id, true, {});
      return ok(res, { ok: true });
    }
    return fail(res, 405, 'method_not_allowed', 'Method not allowed');
  } catch (err) { console.error('catalog error:', err); return fail(res, 500, 'catalog_failed', err.message); }
}
