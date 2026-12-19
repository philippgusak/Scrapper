// No Drizzle migration tooling is required. The catalogue schema is in ../setup_supabase.sql.
const config = {
  out: "./drizzle",
  schema: "./db/schema.ts",
  dialect: "sqlite",
};

export default config;
