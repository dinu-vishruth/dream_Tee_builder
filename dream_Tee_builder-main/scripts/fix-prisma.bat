@echo off
echo Stopping Node.js processes...
taskkill /F /IM node.exe >nul 2>&1

echo Waiting for processes to terminate...
timeout /t 3 /nobreak >nul

echo Generating Prisma Client...
call npx prisma generate

echo.
echo Done! Prisma client generated successfully.
pause

