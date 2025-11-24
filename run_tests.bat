@echo off
REM LogisTech Test Runner
REM Quick test execution script for interviews

echo ========================================
echo LogisTech Warehouse System - Tests
echo ========================================
echo.

REM Set UTF-8 encoding
chcp 65001 > nul

REM Set Python encoding
set PYTHONIOENCODING=utf-8

REM Navigate to project directory
cd /d "%~dp0"

echo Running all unit tests...
echo.

python test_logitech.py

echo.
echo ========================================
echo Tests Complete!
echo ========================================
pause
