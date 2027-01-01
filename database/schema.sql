PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS projects (
  id TEXT PRIMARY KEY, name TEXT NOT NULL, description TEXT NOT NULL, json_data TEXT,
  created_at TEXT NOT NULL, data TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS analyses (
  id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  version INTEGER NOT NULL, created_at TEXT NOT NULL, data TEXT NOT NULL, UNIQUE(project_id, version));
-- the current content (AI result plus user edits) of every analysis version
CREATE TABLE IF NOT EXISTS requirements (
  analysis_id TEXT NOT NULL REFERENCES analyses(id) ON DELETE CASCADE, position INTEGER,
  text TEXT NOT NULL, status TEXT, reason TEXT);
CREATE TABLE IF NOT EXISTS questions (
  analysis_id TEXT NOT NULL REFERENCES analyses(id) ON DELETE CASCADE, position INTEGER,
  question_id TEXT, text TEXT NOT NULL, priority TEXT);
CREATE TABLE IF NOT EXISTS deliverables (
  analysis_id TEXT NOT NULL REFERENCES analyses(id) ON DELETE CASCADE, position INTEGER,
  text TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0);
-- vague terms, decisions, dependencies, conflicts, to be confirmed
CREATE TABLE IF NOT EXISTS analysis_items (
  analysis_id TEXT NOT NULL REFERENCES analyses(id) ON DELETE CASCADE, position INTEGER,
  type TEXT NOT NULL, details TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS answers (
  id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  question_id TEXT NOT NULL, question TEXT NOT NULL, answer TEXT NOT NULL,
  created_at TEXT NOT NULL, data TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS changes (
  id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  information TEXT NOT NULL, created_at TEXT NOT NULL, data TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS briefs (
  id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  version INTEGER NOT NULL, source TEXT NOT NULL, content TEXT NOT NULL,
  created_at TEXT NOT NULL, data TEXT NOT NULL, UNIQUE(project_id, version));
