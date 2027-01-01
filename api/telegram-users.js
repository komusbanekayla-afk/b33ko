import supabase from './db-client.js';
import { cors, fail, ok, rateLimit, authContext, deny, hasRole, readBody, v, audit } from './_lib.js';

export default async function handler(req, res) {
  cors(req, res);
  if (req.method === 'OPTIONS') return res.status(204).end();
  if (!rateLimit(req, res)) return;
  const ctx = await authContext(req);
  if (!ctx || ctx.error || !hasRole(ctx, 'admin')) return deny(res, ctx, 'telegram.allowlist', 'telegram_allowed_users');

  try {
    if (req.method === 'GET') {
      const { data, error } = await supabase.from('telegram_allowed_users')
        .select('id,telegram_user_id,display_name,enabled,created_at,updated_at')
        .order('created_at', { ascending: false });
      if (error) throw error;
      return ok(res, data || []);
    }
    const body = readBody(req);
    if (req.method === 'POST') {
      const telegram_user_id = v.str(body.telegram_user_id || '', 20);
      const display_name = v.optStr(body.display_name, 100);
      if (!telegram_user_id || !/^\d{1,20}$/.test(telegram_user_id)) {
        return fail(res, 400, 'validation', 'Enter a numeric Telegram user ID (not a username).');
      }
      const { data, error } = await supabase.from('telegram_allowed_users')
        .upsert({ telegram_user_id, display_name: display_name || null, enabled: true, added_by: ctx.userId, updated_at: new Date().toISOString() }, { onConflict: 'telegram_user_id' })
        .select('id,telegram_user_id,display_name,enabled,created_at,updated_at').single();
      if (error) throw error;
      await audit(ctx.email, 'telegram.allowlist.add', telegram_user_id, true, {});
      return ok(res, data, 201);
    }
    if (req.method === 'PUT') {
      const id = v.str(body.id || '', 64);
      if (!id || typeof body.enabled !== 'boolean') return fail(res, 400, 'validation', 'id and enabled are required.');
      const { data, error } = await supabase.from('telegram_allowed_users')
        .update({ enabled: body.enabled, updated_at: new Date().toISOString() }).eq('id', id)
        .select('id,telegram_user_id,display_name,enabled,created_at,updated_at').single();
      if (error) throw error;
      await audit(ctx.email, 'telegram.allowlist.update', data.telegram_user_id, true, { enabled: data.enabled });
      return ok(res, data);
    }
    if (req.method === 'DELETE') {
      const id = v.str(body.id || '', 64);
      if (!id) return fail(res, 400, 'validation', 'id is required.');
      const { data, error } = await supabase.from('telegram_allowed_users').delete().eq('id', id).select('telegram_user_id').single();
      if (error) throw error;
      await audit(ctx.email, 'telegram.allowlist.remove', data.telegram_user_id, true, {});
      return ok(res, { deleted: true });
    }
    return fail(res, 405, 'method_not_allowed', 'Method not allowed');
  } catch (error) {
    console.error('Telegram allowlist API error:', error && error.code ? error.code : 'Error');
    return fail(res, 500, 'telegram_allowlist_failed', 'Could not update Telegram access. Check that the allowlist migration has been applied.');
  }
}
