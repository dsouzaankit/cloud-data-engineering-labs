-- Azure SQL, database retaildb. Run on 2026-12-16 in the portal query editor, one numbered step at a time.
-- Replace <factory-name> with the data factory of your session (starts with adf-lab-).

-- 1. Control table: one row per table, holding the newest ModifiedDate already copied
CREATE TABLE dbo.WatermarkTable (
    TableName      NVARCHAR(128) NOT NULL PRIMARY KEY,
    WatermarkValue DATETIME2     NOT NULL
);
INSERT INTO dbo.WatermarkTable VALUES ('SalesLT.SalesOrderHeader', '1900-01-01');

-- 2. Procedure the pipeline calls last (run on its own)
CREATE PROCEDURE dbo.usp_UpdateWatermark
    @TableName    NVARCHAR(128),
    @NewWatermark DATETIME2
AS
BEGIN
    UPDATE dbo.WatermarkTable
    SET WatermarkValue = @NewWatermark
    WHERE TableName = @TableName;
END

-- 3. Passwordless user for the factory's managed identity
CREATE USER [<factory-name>] FROM EXTERNAL PROVIDER;
ALTER ROLE db_datareader ADD MEMBER [<factory-name>];
GRANT UPDATE ON dbo.WatermarkTable TO [<factory-name>];
GRANT EXECUTE ON dbo.usp_UpdateWatermark TO [<factory-name>];

-- 4. Checks before the first run
SELECT TableName, WatermarkValue FROM dbo.WatermarkTable;
SELECT COUNT(*) AS orders, MIN(ModifiedDate) AS oldest, MAX(ModifiedDate) AS newest
FROM SalesLT.SalesOrderHeader;

-- 5. After runs 1 and 2: change one order, then run the pipeline a third time
UPDATE SalesLT.SalesOrderHeader
SET Comment = 'Customer called to confirm delivery address', ModifiedDate = GETDATE()
WHERE SalesOrderID = 71774;

SELECT SalesOrderID, Comment, ModifiedDate
FROM SalesLT.SalesOrderHeader
WHERE SalesOrderID = 71774;

-- 6. After run 3: the watermark should equal the changed order's ModifiedDate
SELECT w.WatermarkValue, o.ModifiedDate
FROM dbo.WatermarkTable w CROSS JOIN SalesLT.SalesOrderHeader o
WHERE o.SalesOrderID = 71774;
