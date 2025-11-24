@echo off
REM LogisTech Demo Runner
REM Quick demo script for interviews

echo ========================================
echo LogisTech Warehouse System - Demo
echo ========================================
echo.

REM Set UTF-8 encoding
chcp 65001 > nul

REM Set Python encoding
set PYTHONIOENCODING=utf-8

REM Navigate to project directory
cd /d "%~dp0"

echo Running comprehensive demo...
echo.

python demo.py

echo.
echo ========================================
echo Demo Complete!
echo ========================================
pause
