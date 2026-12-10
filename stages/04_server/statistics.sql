-- Run as technical owner. Docker enables shared_preload_libraries and track_io_timing.
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
-- Most frequently executed queries (avoid publishing query text containing secrets).
SELECT queryid,calls,round(total_exec_time::numeric,2) AS total_ms,round(mean_exec_time::numeric,2) AS mean_ms FROM pg_stat_statements ORDER BY calls DESC LIMIT 10;
-- Most expensive total execution time.
SELECT queryid,calls,round(total_exec_time::numeric,2) AS total_ms,shared_blks_hit,shared_blks_read FROM pg_stat_statements ORDER BY total_exec_time DESC LIMIT 10;
-- Table scan statistics.
SELECT relname,seq_scan,seq_tup_read,idx_scan,n_live_tup FROM pg_stat_user_tables WHERE schemaname='bank' ORDER BY seq_tup_read DESC;
-- Index use.
SELECT relname,indexrelname,idx_scan,idx_tup_read,idx_tup_fetch,pg_size_pretty(pg_relation_size(indexrelid)) AS size FROM pg_stat_user_indexes WHERE schemaname='bank' ORDER BY idx_scan DESC;
-- Disk use: total includes indexes and TOAST.
SELECT relname,pg_size_pretty(pg_relation_size(relid)) AS heap,pg_size_pretty(pg_indexes_size(relid)) AS indexes,pg_size_pretty(pg_total_relation_size(relid)) AS total FROM pg_stat_user_tables WHERE schemaname='bank' ORDER BY pg_total_relation_size(relid) DESC;
