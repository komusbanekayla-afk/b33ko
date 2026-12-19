// Mock Supabase client for offline mode
// Returns empty operations that won't break the API

let mockDb = {
  agents: [],
  tasks: [],
  memories: [],
  conversations: [],
  catalog_items: [],
  queue_jobs: [],
  app_settings: [],
  approvals: [],
  schedules: [],
};

const mockTable = {
  select: (...args) => ({
    eq: (...args) => ({
      maybeSingle: () => Promise.resolve({ data: null, error: null }),
      select: (...args) => ({
        order: () => ({
          limit: () => Promise.resolve({ data: [], error: null }),
        }),
      }),
    }),
    order: () => ({
      limit: () => Promise.resolve({ data: [], error: null }),
    }),
    limit: () => Promise.resolve({ data: [], error: null }),
  }),
  insert: (data) => ({
    select: () => Promise.resolve({ data: { id: Date.now(), ...data[0] }, error: null }),
  }),
  update: (data) => ({
    eq: () => Promise.resolve({ data: { ...data }, error: null }),
  }),
  delete: () => ({
    eq: () => Promise.resolve({ data: null, error: null }),
  }),
};

const createClient = () => ({
  from: (table) => mockTable,
  rpc: () => Promise.resolve({ data: null, error: null }),
});

export default createClient();