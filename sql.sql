-- Transactions table
CREATE TABLE dbo.Transactions (
    TransactionID    BIGINT       PRIMARY KEY,
    AccountID        BIGINT       NOT NULL,
    TransactionTime  DATETIME2    NOT NULL,
    Amount           DECIMAL(18,4) NOT NULL,
    MerchantID       BIGINT       NULL,
    MCC              VARCHAR(10)  NULL,
    Channel          VARCHAR(50)  NULL, -- e.g., ATM, POS, Online
    Location         VARCHAR(100) NULL,
    IsFraud          BIT          NULL, -- label (NULL for unlabeled new data)
    CreatedAt        DATETIME2    DEFAULT SYSUTCDATETIME()
);

CREATE TABLE FraudFlags (
    FlagID INT IDENTITY(1,1) PRIMARY KEY,
    TransactionID INT NOT NULL,
    AccountID INT NOT NULL,
    Score FLOAT NOT NULL,          -- Model probability of fraud
    IsFraud BIT NOT NULL,         -- 1 = fraud, 0 = legit
    CreatedAt DATETIME NOT NULL DEFAULT GETDATE(),
    Notes NVARCHAR(255) NULL      -- Optional description or reason
);

-- Generate 500 random transactions
INSERT INTO Transactions (AccountID, TransactionTime, Amount, MerchantID, MCC, Channel, Location, IsFraud, CreatedAt)
SELECT TOP 500
    100 + (ABS(CHECKSUM(NEWID())) % 50) AS AccountID,  -- random accounts 100-149
    DATEADD(MINUTE, ABS(CHECKSUM(NEWID())) % 10000, GETDATE()) AS TransactionTime,
    CAST(ROUND(RAND(CHECKSUM(NEWID())) * 50000, 2) AS DECIMAL(10,2)) AS Amount,
    2000 + (ABS(CHECKSUM(NEWID())) % 10) AS MerchantID,  -- 2000-2009
    5000 + (ABS(CHECKSUM(NEWID())) % 100) AS MCC,        -- 5000-5099
    CASE (ABS(CHECKSUM(NEWID())) % 3)
        WHEN 0 THEN 'POS'
        WHEN 1 THEN 'Online'
        ELSE 'ATM'
    END AS Channel,
    CASE (ABS(CHECKSUM(NEWID())) % 3)
        WHEN 0 THEN 'Manila'
        WHEN 1 THEN 'Cebu'
        ELSE 'Davao'
    END AS Location,
    CASE WHEN RAND(CHECKSUM(NEWID())) > 0.85 THEN 1 ELSE 0 END AS IsFraud, -- ~15% fraud
    GETDATE() AS CreatedAt
FROM sys.objects a
CROSS JOIN sys.objects b;  -- create enough rows