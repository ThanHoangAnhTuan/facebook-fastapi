# Database Migrations

This directory contains SQL migration scripts for the Auth Service database schema changes.

## Running Migrations

### Apply Migration

To apply a migration, run the SQL script against your PostgreSQL database:

```bash
# Using psql
psql -U postgres -d facebook_auth -f migrations/001_create_refresh_tokens_table.sql

# Using environment variables
psql -U $POSTGRES_USER -d $POSTGRES_DB -f migrations/001_create_refresh_tokens_table.sql
```

### Rollback Migration

To rollback a migration, run the corresponding rollback script:

```bash
# Using psql
psql -U postgres -d facebook_auth -f migrations/001_create_refresh_tokens_table_rollback.sql
```

## Migration History

| Version | Description | Date | Applied |
|---------|-------------|------|---------|
| 001 | Create refresh_tokens table for session management | 2025-10-13 | No |

## Migration Files

- `001_create_refresh_tokens_table.sql` - Creates refresh_tokens table with indexes
- `001_create_refresh_tokens_table_rollback.sql` - Drops refresh_tokens table

## Notes

- Always backup your database before running migrations
- Test migrations in a development environment first
- Run rollback scripts if migration fails
- Update the migration history table after applying migrations
