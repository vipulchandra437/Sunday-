@echo off
set timestamp=%date:~10,4%-%date:~4,2%-%date:~7,2%-%time:~0,2%-%time:~3,2%-%time:~6,2%
echo Creating recovery snapshot at %timestamp%
git -C "D:\Project Work\sunday" rev-parse HEAD > recovery_head.txt
git -C "D:\Project Work\sunday" diff --name-only > recovery_files.txt
echo "Snapshot complete:"
cat recovery_head.txt
echo.
cat recovery_files.txt