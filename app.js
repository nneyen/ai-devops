// Demo only. Never print connection details or contact a real database.
if (!process.env.DATABASE_URL) {
  throw new Error("DATABASE_URL is not set");
}
console.log("Database configuration present");
