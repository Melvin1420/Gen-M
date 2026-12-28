# Database backup and restore

## Back up
    .\scripts\backup_db.ps1
Saves backups\gen_m_<date>_<time>.sql. The folder is ignored by Git because
dumps contain user data and password hashes. Keep a copy on another machine.

## Test a restore
    .\scripts\test_restore.ps1
Loads the newest backup into gen_m_restore_test and compares row counts.
Run it with the app stopped, straight after a backup.

## Real recovery
Stop the app, create an empty gen_m database, then in the mysql client run:
    USE gen_m;
    SOURCE C:/path/to/backup.sql;
