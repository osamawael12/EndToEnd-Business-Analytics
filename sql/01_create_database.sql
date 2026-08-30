/*
===============================================================================
Project      : Emirates Retail Group (ERG)
Database     : BusinessAnalyticsDB
Script       : 01_create_database.sql
Purpose      : Create the project database
Platform     : Microsoft SQL Server
Schema       : dbo
===============================================================================
*/

USE master;
GO


-- ============================================================================
-- Create Database
-- ============================================================================

IF DB_ID(N'BusinessAnalyticsDB') IS NULL
BEGIN
    PRINT 'Creating BusinessAnalyticsDB...';

    CREATE DATABASE BusinessAnalyticsDB;

    PRINT 'BusinessAnalyticsDB created successfully.';
END
ELSE
BEGIN
    PRINT 'BusinessAnalyticsDB already exists. No database was created.';
END;
GO


-- ============================================================================
-- Use Project Database
-- ============================================================================

USE BusinessAnalyticsDB;
GO


-- ============================================================================
-- Verify Database
-- ============================================================================

SELECT
    DB_NAME() AS CurrentDatabase,
    SUSER_SNAME() AS CurrentLogin,
    @@SERVERNAME AS ServerName;
GO